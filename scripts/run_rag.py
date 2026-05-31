#!/usr/bin/env python3
"""
run_rag.py â€” Run one model over a dataset with RAG-augmented prompts.

Retrieves the top-k most relevant ATT&CK technique descriptions for each
CTI sentence (TF-IDF cosine similarity over attack_techniques_20.json) and
injects them into the prompt before the allowed-technique list.

Usage:
    # Local model, full benchmark (defaults to benchmark_200.json)
    python scripts/run_rag.py --provider ollama --model qwen2.5:14b --runs 3

    # Closed model, pilot subset
    python scripts/run_rag.py --provider openai --model gpt-4o --data data/pilot_40.json --runs 3

Output file is auto-named:
    rag_{local|closed}_{data_stem}_outputs.json  (saved in outputs/)
"""
import argparse
import json
import os
import re
import time
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

TECHNIQUES_PATH = ROOT / "data" / "attack_techniques_20.json"
PROMPT_PATH = ROOT / "prompts" / "rag_prompt.txt"
SCHEMA_PATH = ROOT / "prompts" / "output_schema.json"
OUT_DIR = ROOT / "outputs"

ALLOWED_IDS = {
    "T1566", "T1190", "T1078", "T1059", "T1059.001",
    "T1053.005", "T1547.001", "T1543.003", "T1003", "T1003.001",
    "T1558.003", "T1562.001", "T1112", "T1087", "T1018",
    "T1021", "T1570", "T1071", "T1105", "T1041",
}

SEEDS = [1, 2, 3]



# â”€â”€ file helpers â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def read_json(path: Path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def read_text(path: Path) -> str:
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def get_sentence(example: dict) -> str:
    return example.get("cti_sentence") or example.get("text", "")


# â”€â”€ RAG retrieval â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def build_retriever(techniques: list, top_k: int = 3):
    """
    Build a TF-IDF retriever over the 20 ATT&CK technique documents.
    Returns a callable: retrieve(query_sentence) -> context_string
    """
    # Each document = name + tactic + summary + description + examples + disambiguation
    def doc_text(t):
        parts = [
            f"{t['id']} {t['name']} ({t['tactic']})",
            t.get("summary", ""),
            t.get("description", ""),
            t.get("procedure_examples", ""),
            t.get("confusable_notes", ""),
        ]
        return " ".join(p for p in parts if p)

    docs = [doc_text(t) for t in techniques]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    doc_matrix = vectorizer.fit_transform(docs)

    def retrieve(query: str) -> str:
        q_vec = vectorizer.transform([query])
        sims = cosine_similarity(q_vec, doc_matrix).flatten()
        top_indices = np.argsort(sims)[::-1][:top_k]
        chunks = []
        for idx in top_indices:
            t = techniques[idx]
            chunk_parts = [f"[{t['id']}] {t['name']} - {t['tactic']}"]
            if t.get("summary"):
                chunk_parts.append(t["summary"])
            chunk_parts.extend([
                t["description"],
                f"Confusable with: {', '.join(t.get('confusable_with', []))}",
                f"Key distinction: {t.get('confusable_notes', '')}",
            ])
            chunks.append("\n".join(chunk_parts))
        return "\n\n".join(chunks)

    return retrieve


def build_rag_prompt(template: str, sentence: str, context: str) -> str:
    """Fill {cti_sentence} and {retrieved_context} placeholders in rag_prompt.txt."""
    return template.replace("{cti_sentence}", sentence).replace("{retrieved_context}", context)


# â”€â”€ JSON parsing â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def _try_parse(s: str):
    try:
        return json.loads(s)
    except Exception:
        return None


def _strip_fences(s: str) -> str:
    s = re.sub(r"^```(?:json)?\s*", "", s, flags=re.MULTILINE)
    s = re.sub(r"\s*```$", "", s, flags=re.MULTILINE)
    return s.strip()


def parse_output(raw: str) -> tuple:
    text = raw.strip()
    parsed = _try_parse(text)
    if isinstance(parsed, dict):
        return parsed, True
    parsed = _try_parse(_strip_fences(text))
    if isinstance(parsed, dict):
        return parsed, True
    return None, False


# â”€â”€ model calls â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def call_openai(client, model: str, prompt: str, temperature: float) -> tuple:
    t0 = time.perf_counter()
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        response_format={"type": "json_object"},
    )
    return resp.choices[0].message.content, (time.perf_counter() - t0) * 1000


def call_ollama(client, model: str, prompt: str, temperature: float, seed: int, schema: dict) -> tuple:
    t0 = time.perf_counter()
    resp = client.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        format=schema,
        options={"temperature": temperature, "seed": seed},
    )
    return resp.message.content, (time.perf_counter() - t0) * 1000


# â”€â”€ output naming â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def output_name(provider: str, data_path: Path) -> str:
    label = "local" if provider == "ollama" else "closed"
    stem = data_path.stem  # e.g. "benchmark_200" or "pilot_40"
    return f"rag_{label}_{stem}_outputs.json"


# â”€â”€ main eval loop â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def run_eval(args):
    data_path = ROOT / args.data
    examples = read_json(data_path)
    base_prompt_tpl = read_text(PROMPT_PATH)
    schema = read_json(SCHEMA_PATH)
    techniques = read_json(TECHNIQUES_PATH)

    retrieve = build_retriever(techniques, top_k=args.top_k)

    if args.provider == "openai":
        import openai
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError("OPENAI_API_KEY not set. Add it to .env")
        client = openai.OpenAI(api_key=api_key)
    else:
        import ollama
        client = ollama.Client()

    out_name = args.output or output_name(args.provider, data_path)
    OUT_DIR.mkdir(exist_ok=True)
    out_path = OUT_DIR / out_name

    # â”€â”€ dry-run validation on 3 examples â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    print(f"RAG top-k={args.top_k}. Validating on 3 examples...")
    failures = []
    for ex in examples[:3]:
        sentence = get_sentence(ex)
        context = retrieve(sentence)
        prompt = build_rag_prompt(base_prompt_tpl, sentence, context)
        try:
            if args.provider == "openai":
                raw, _ = call_openai(client, args.model, prompt, args.temperature)
            else:
                raw, _ = call_ollama(client, args.model, prompt, args.temperature, SEEDS[0], schema)
            parsed, valid = parse_output(raw)
            status = "OK" if valid else "PARSE FAIL"
            if not valid:
                failures.append(ex["id"])
        except Exception as e:
            status = f"ERROR: {e}"
            failures.append(ex["id"])
        print(f"  {ex['id']}: {status}")

    if failures:
        raise RuntimeError(
            f"Validation failed for {', '.join(failures)}. "
            "Fix the provider/model setup before the full run."
        )
    print(f"Validation passed. Running {len(examples)} examples Ã— {args.runs} runs.\n")

    # â”€â”€ main evaluation loop â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    all_runs = []
    for run_idx in range(args.runs):
        seed = SEEDS[run_idx] if run_idx < len(SEEDS) else run_idx + 1
        run_results = []

        for ex in tqdm(examples, desc=f"Run {run_idx + 1}/{args.runs}"):
            sentence = get_sentence(ex)
            context = retrieve(sentence)
            prompt = build_rag_prompt(base_prompt_tpl, sentence, context)

            try:
                if args.provider == "openai":
                    raw, latency = call_openai(client, args.model, prompt, args.temperature)
                else:
                    raw, latency = call_ollama(client, args.model, prompt, args.temperature, seed, schema)
            except Exception as e:
                raw, latency = "", 0.0
                print(f"\n  ERROR on {ex['id']}: {e}")

            parsed, json_valid = parse_output(raw)
            predicted_id = (parsed.get("technique_id", "") if parsed else "") or ""
            invalid_id = predicted_id not in ALLOWED_IDS

            run_results.append({
                "id": ex["id"],
                "gold_technique_id": ex["gold_technique_id"],
                "difficulty": ex.get("difficulty", ""),
                "confusable_with": ex.get("confusable_with", []),
                "retrieved_context_ids": _context_ids(context),
                "raw_output": raw,
                "parsed": parsed,
                "json_valid": json_valid,
                "invalid_id": invalid_id,
                "latency_ms": round(latency, 1),
            })

        all_runs.append({"run_id": run_idx + 1, "seed": seed, "results": run_results})
        print(f"Run {run_idx + 1} complete.")

    output = {
        "model": args.model,
        "provider": args.provider,
        "temperature": args.temperature,
        "rag": True,
        "top_k": args.top_k,
        "runs": all_runs,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print(f"\nSaved -> {out_path}")
    print(f"Compute metrics with:")
    print(f"  python scripts/compute_metrics.py --input {out_path}")


def _context_ids(context: str) -> list:
    """Extract technique IDs mentioned in the retrieved context string."""
    return re.findall(r"\[?(T\d{4}(?:\.\d{3})?)\]?", context)


# â”€â”€ CLI â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def main():
    p = argparse.ArgumentParser(description="RAG-augmented model evaluation")
    p.add_argument("--provider", choices=["openai", "ollama"], required=True)
    p.add_argument("--model", required=True, help="e.g. gpt-4o  or  qwen2.5:14b")
    p.add_argument("--data", default="data/benchmark_200.json",
                   help="Dataset path relative to project root (default: data/benchmark_200.json)")
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--temperature", type=float, default=0.2)
    p.add_argument("--top_k", type=int, default=3,
                   help="Number of ATT&CK techniques to retrieve per sentence (default: 3)")
    p.add_argument("--output", default=None,
                   help="Override output filename in outputs/ (default: auto-named)")
    run_eval(p.parse_args())


if __name__ == "__main__":
    main()

