#!/usr/bin/env python3
"""
compute_metrics.py — Compute all evaluation metrics from run_pilot.py output.

Usage:
    python scripts/compute_metrics.py --input outputs/closed_model_outputs.json
    python scripts/compute_metrics.py --input outputs/local_model_outputs.json --csv results.csv
"""
import argparse
import csv
import json
import statistics
from collections import Counter

import numpy as np
from sklearn.metrics import f1_score
from tabulate import tabulate

ALLOWED_IDS = {
    "T1566", "T1190", "T1078", "T1059", "T1059.001",
    "T1053.005", "T1547.001", "T1543.003", "T1003", "T1003.001",
    "T1558.003", "T1562.001", "T1112", "T1087", "T1018",
    "T1021", "T1570", "T1071", "T1105", "T1041",
}


# ── data helpers ────────────────────────────────────────────────────────────

def load_outputs(path: str) -> dict:
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Could not find input file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Input file is empty or invalid JSON: {path}. Run scripts/run_pilot.py successfully first."
        ) from exc
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object at the top level in {path}.")
    return data


def parsed_dict(result: dict):
    parsed = result.get("parsed")
    return parsed if isinstance(parsed, dict) else None


def get_predictions(run: dict) -> list:
    preds = []
    for r in run["results"]:
        pred = ""
        parsed = parsed_dict(r)
        if parsed:
            pred = parsed.get("technique_id", "") or ""
        preds.append(pred)
    return preds


def get_top3(run: dict) -> list:
    top3_lists = []
    for r in run["results"]:
        top3 = []
        parsed = parsed_dict(r)
        if parsed and parsed.get("top_3_candidates"):
            top3 = [c.get("technique_id", "") for c in parsed["top_3_candidates"]]
        top3_lists.append(top3)
    return top3_lists


# ── metric functions ─────────────────────────────────────────────────────────

def exact_match(golds: list, preds: list) -> float:
    if not golds:
        return 0.0
    return sum(g == p for g, p in zip(golds, preds)) / len(golds)


def macro_f1(golds: list, preds: list) -> float:
    labels = sorted(ALLOWED_IDS)
    safe_preds = [p if p in ALLOWED_IDS else "__invalid__" for p in preds]
    return f1_score(golds, safe_preds, labels=labels, average="macro", zero_division=0)


def top3_accuracy(golds: list, top3_lists: list) -> float:
    if not golds:
        return 0.0
    return sum(g in t3 for g, t3 in zip(golds, top3_lists)) / len(golds)


def invalid_id_rate(preds: list) -> float:
    if not preds:
        return 0.0
    return sum(p not in ALLOWED_IDS for p in preds) / len(preds)


def json_validity_rate(run: dict) -> float:
    results = run["results"]
    if not results:
        return 0.0
    return sum(1 for r in results if r.get("json_valid")) / len(results)


def hard_subset_accuracy(results: list, preds: list):
    pairs = [(r["gold_technique_id"], p) for r, p in zip(results, preds)
             if r.get("difficulty") == "hard"]
    if not pairs:
        return None
    return sum(g == p for g, p in pairs) / len(pairs)


def confusable_pair_accuracy(results: list, preds: list):
    pairs = [(r["gold_technique_id"], p) for r, p in zip(results, preds)
             if r.get("confusable_with")]
    if not pairs:
        return None
    return sum(g == p for g, p in pairs) / len(pairs)


def confusable_wrong_label_rate(results: list, preds: list):
    """
    Among wrong predictions on confusable examples,
    the fraction that land inside the annotated confusable_with set.
    A high rate means the model confuses the right pairs, not random noise.
    """
    wrong_confusable = [
        (r, p) for r, p in zip(results, preds)
        if r.get("confusable_with") and r["gold_technique_id"] != p
    ]
    if not wrong_confusable:
        return None
    in_set = sum(p in r["confusable_with"] for r, p in wrong_confusable)
    return in_set / len(wrong_confusable)


def consistency(all_run_preds: list) -> float:
    """Fraction of examples where every run produced the same prediction."""
    if len(all_run_preds) < 2:
        return 1.0
    n = len(all_run_preds[0])
    agree = sum(
        len({all_run_preds[r][i] for r in range(len(all_run_preds))}) == 1
        for i in range(n)
    )
    return agree / n if n else 0.0


def majority_vote_accuracy(golds: list, all_run_preds: list) -> float:
    majority_preds = []
    for i in range(len(golds)):
        votes = [all_run_preds[r][i] for r in range(len(all_run_preds))]
        majority_preds.append(Counter(votes).most_common(1)[0][0])
    return exact_match(golds, majority_preds)


def latency_stats(run: dict) -> tuple:
    latencies = [r["latency_ms"] for r in run["results"] if r.get("latency_ms")]
    if not latencies:
        return 0.0, 0.0
    return statistics.median(latencies), float(np.percentile(latencies, 95))


# ── main computation ──────────────────────────────────────────────────────────

def compute_all(data: dict) -> tuple:
    runs = data.get("runs", [])
    if not runs:
        raise ValueError("No runs found in the input JSON.")
    if not runs[0].get("results"):
        raise ValueError("The first run has no results to score.")
    golds = [r["gold_technique_id"] for r in runs[0]["results"]]

    all_run_preds = [get_predictions(run) for run in runs]
    all_top3 = [get_top3(run) for run in runs]

    per_run_rows = []
    for i, run in enumerate(runs):
        preds = all_run_preds[i]
        top3 = all_top3[i]
        p50, p95 = latency_stats(run)
        per_run_rows.append({
            "run": i + 1,
            "acc": exact_match(golds, preds),
            "macro_f1": macro_f1(golds, preds),
            "top3_acc": top3_accuracy(golds, top3),
            "hard_acc": hard_subset_accuracy(run["results"], preds),
            "confusable_acc": confusable_pair_accuracy(run["results"], preds),
            "confusable_wrong_rate": confusable_wrong_label_rate(run["results"], preds),
            "invalid_id": invalid_id_rate(preds),
            "json_valid": json_validity_rate(run),
            "p50_ms": p50,
            "p95_ms": p95,
        })

    cons = consistency(all_run_preds)
    mv_acc = majority_vote_accuracy(golds, all_run_preds) if len(runs) > 1 else None

    return per_run_rows, cons, mv_acc, golds, all_run_preds, runs


def per_technique_accuracy(golds: list, all_run_preds: list) -> dict:
    """Accuracy per technique averaged across runs."""
    from collections import defaultdict
    counts = defaultdict(int)
    correct = defaultdict(int)
    for preds in all_run_preds:
        for g, p in zip(golds, preds):
            counts[g] += 1
            if g == p:
                correct[g] += 1
    return {tid: correct[tid] / counts[tid] for tid in sorted(counts)}


# ── formatting ────────────────────────────────────────────────────────────────

def fmt(v) -> str:
    if v is None:
        return "N/A"
    if isinstance(v, float):
        return f"{v:.3f}"
    return str(v)


def print_report(data: dict, per_run_rows: list, cons: float, mv_acc, golds: list,
                 all_run_preds: list, runs: list):
    model = data.get("model", "?")
    provider = data.get("provider", "?")
    temp = data.get("temperature", "?")

    print(f"\n{'='*70}")
    print(f"  Model: {model}   Provider: {provider}   Temp: {temp}   Runs: {len(runs)}")
    print(f"{'='*70}")

    headers = [
        "Run", "Acc", "Macro-F1", "Top-3", "Hard Acc",
        "Confusable Acc", "Conf Wrong%", "Invalid ID", "JSON Valid", "p50ms", "p95ms",
    ]
    table = [
        [
            row["run"],
            fmt(row["acc"]),
            fmt(row["macro_f1"]),
            fmt(row["top3_acc"]),
            fmt(row["hard_acc"]),
            fmt(row["confusable_acc"]),
            fmt(row["confusable_wrong_rate"]),
            fmt(row["invalid_id"]),
            fmt(row["json_valid"]),
            fmt(row["p50_ms"]),
            fmt(row["p95_ms"]),
        ]
        for row in per_run_rows
    ]
    print(tabulate(table, headers=headers, tablefmt="github"))

    print(f"\n  Consistency (all runs agree): {fmt(cons)}")
    if mv_acc is not None:
        print(f"  Majority-Vote Accuracy:       {fmt(mv_acc)}")

    # Per-technique breakdown
    pt = per_technique_accuracy(golds, all_run_preds)
    print(f"\n{'-'*40}")
    print("  Per-Technique Accuracy (avg across runs):")
    print(f"{'-'*40}")
    tech_table = [[tid, fmt(acc)] for tid, acc in pt.items()]
    print(tabulate(tech_table, headers=["Technique", "Acc"], tablefmt="simple"))
    print()


def save_csv(path: str, per_run_rows: list):
    if not per_run_rows:
        raise ValueError("No per-run rows available to save.")
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=per_run_rows[0].keys())
        writer.writeheader()
        writer.writerows(per_run_rows)
    print(f"CSV saved -> {path}")


def main():
    p = argparse.ArgumentParser(description="Compute metrics from run_pilot.py output")
    p.add_argument("--input", required=True, help="Path to model outputs JSON")
    p.add_argument("--csv", default=None, help="Optional path to save per-run CSV")
    args = p.parse_args()

    data = load_outputs(args.input)
    per_run_rows, cons, mv_acc, golds, all_run_preds, runs = compute_all(data)
    print_report(data, per_run_rows, cons, mv_acc, golds, all_run_preds, runs)

    if args.csv:
        save_csv(args.csv, per_run_rows)


if __name__ == "__main__":
    main()
