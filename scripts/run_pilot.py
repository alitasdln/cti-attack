#!/usr/bin/env python3
"""
run_pilot.py — Run one model over pilot_40.json and save raw outputs.

Usage:
    python scripts/run_pilot.py --provider openai --model gpt-4o --runs 3
    python scripts/run_pilot.py --provider ollama --model qwen2.5:32b --runs 3
    python scripts/run_pilot.py --provider ollama --model qwen2.5:32b --runs 3 --output my_outputs.json
"""
import argparse
import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
PILOT_PATH = ROOT / "data" / "pilot_40.json"
PROMPT_PATH = ROOT / "prompts" / "base_prompt.txt"
SCHEMA_PATH = ROOT / "prompts" / "output_schema.json"
OUT_DIR = ROOT / "outputs"

ALLOWED_IDS = {
    "T1566", "T1190", "T1078", "T1059", "T1059.001",
    "T1053.005", "T1547.001", "T1543.003", "T1003", "T1003.001",
    "T1558.003", "T1562.001", "T1112", "T1087", "T1018",
    "T1021", "T1570", "T1071", "T1105", "T1041",
}

SEEDS = [1, 2, 3]


def read_json(path: Path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def read_text(path: Path) -> str:
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def load_data():
    return read_json(PILOT_PATH)


def load_prompt():
    return read_text(PROMPT_PATH)


def load_schema():
    return read_json(SCHEMA_PATH)


def get_sentence(example: dict) -> str:
    # Support both field names: pilot uses "cti_sentence", benchmark uses "text"
    return example.get("cti_sentence") or example.get("text", "")


def fill_prompt(template: str, sentence: str) -> str:
    return template.replace("{cti_sentence}", sentence)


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
    """Return (parsed_dict_or_None, json_valid_bool). Tries stripping markdown fences on failure."""
    text = raw.strip()
    parsed = _try_parse(text)
    if parsed is not None:
        return (parsed if isinstance(parsed, dict) else None), True
    parsed = _try_parse(_strip_fences(text))
    if parsed is not None:
        return (parsed if isinstance(parsed, dict) else None), True
    return None, False


def call_openai(client, model: str, prompt: str, temperature: float) -> tuple:
    t0 = time.perf_counter()
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
        response_format={"type": "json_object"},
    )
    latency = (time.perf_counter() - t0) * 1000
    return resp.choices[0].message.content, latency


def call_ollama(client, model: str, prompt: str, temperature: float, seed: int, schema: dict) -> tuple:
    t0 = time.perf_counter()
    resp = client.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        format=schema,
        options={"temperature": temperature, "seed": seed},
    )
    latency = (time.perf_counter() - t0) * 1000
    return resp.message.content, latency


def run_eval(args):
    examples = load_data()
    prompt_tpl = load_prompt()
    schema = load_schema()

    if args.provider == "openai":
        import openai
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError("OPENAI_API_KEY not set. Add it to .env or environment.")
        client = openai.OpenAI(api_key=api_key)
    else:
        import ollama
        client = ollama.Client()

    out_name = args.output or (
        "closed_model_outputs.json" if args.provider == "openai" else "local_model_outputs.json"
    )
    OUT_DIR.mkdir(exist_ok=True)
    out_path = OUT_DIR / out_name

    # --- dry-run validation: test 3 examples before full run ---
    print("Validating on 3 examples before full run...")
    validation_failures = []
    for ex in examples[:3]:
        sentence = get_sentence(ex)
        prompt = fill_prompt(prompt_tpl, sentence)
        try:
            if args.provider == "openai":
                raw, _ = call_openai(client, args.model, prompt, args.temperature)
            else:
                raw, _ = call_ollama(client, args.model, prompt, args.temperature, SEEDS[0], schema)
            parsed, json_valid = parse_output(raw)
            valid = json_valid and isinstance(parsed, dict)
            status = "OK" if valid else "PARSE FAIL"
            if not valid:
                validation_failures.append(ex["id"])
        except Exception as e:
            status = f"ERROR: {e}"
            validation_failures.append(ex["id"])
        print(f"  {ex['id']}: {status}")
    if validation_failures:
        failed = ", ".join(validation_failures)
        raise RuntimeError(
            f"Validation failed for {failed}. Fix the provider/model setup or JSON output before the full pilot run."
        )
    print("Validation done. Starting full pilot run.\n")

    all_runs = []
    for run_idx in range(args.runs):
        seed = SEEDS[run_idx] if run_idx < len(SEEDS) else run_idx + 1
        run_results = []

        for ex in tqdm(examples, desc=f"Run {run_idx + 1}/{args.runs}"):
            sentence = get_sentence(ex)
            prompt = fill_prompt(prompt_tpl, sentence)
            try:
                if args.provider == "openai":
                    raw, latency = call_openai(client, args.model, prompt, args.temperature)
                else:
                    raw, latency = call_ollama(client, args.model, prompt, args.temperature, seed, schema)
            except Exception as e:
                raw = ""
                latency = 0.0
                print(f"\n  ERROR on {ex['id']}: {e}")

            parsed, json_valid = parse_output(raw)
            predicted_id = (parsed.get("technique_id", "") if parsed else "") or ""
            invalid_id = predicted_id not in ALLOWED_IDS

            run_results.append({
                "id": ex["id"],
                "gold_technique_id": ex["gold_technique_id"],
                "difficulty": ex.get("difficulty", ""),
                "confusable_with": ex.get("confusable_with", []),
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
        "runs": all_runs,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print(f"\nSaved -> {out_path}")
    print(f"Compute metrics with:")
    print(f"  python scripts/compute_metrics.py --input {out_path}")


def main():
    p = argparse.ArgumentParser(description="Evaluate a model on pilot_40.json")
    p.add_argument("--provider", choices=["openai", "ollama"], required=True)
    p.add_argument("--model", required=True, help="e.g. gpt-4o  or  qwen2.5:32b")
    p.add_argument("--runs", type=int, default=3, help="Number of runs (default 3)")
    p.add_argument("--temperature", type=float, default=0.2, help="Sampling temperature (default 0.2)")
    p.add_argument("--output", default=None, help="Override output filename in outputs/")
    run_eval(p.parse_args())


if __name__ == "__main__":
    main()
