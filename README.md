# Are We Closer Now?

## BGK601 Bahar 2025-2026 - Final Project

Pilot-scale evaluation of four LLMs on closed-set CTI-to-MITRE ATT&CK technique mapping, with and without TF-IDF retrieval-augmented generation (RAG).

## Research Questions

**RQ1** - Do modern LLMs surpass the F1 ~60-70 threshold established by BERT-era systems on this task?  
**RQ2** - Does TF-IDF RAG reduce confusable ATT&CK technique errors?

## Task Definition

- **Input:** short CTI sentence or paragraph
- **Output:** exactly one ATT&CK Enterprise technique ID from a fixed 20-technique allowed list
- **Setting:** closed-set, single-label classification, exact-match evaluation

## Models Evaluated

| Model | Provider | Conditions |
|---|---|---|
| gpt-4o | OpenAI API | Baseline + RAG |
| gpt-4o-mini | OpenAI API | Baseline + RAG |
| qwen2.5:14b | Ollama (local) | Baseline + RAG |
| llama3.2:3b | Ollama (local) | Baseline + RAG |

## Datasets

| Dataset | Size | Used for |
|---|---|---|
| `data/pilot_40.json` | 40 examples (2 per technique) | Cross-model comparison (all 8 conditions) |
| `data/benchmark_200.json` | 200 examples (10 per technique) | Supplemental runs for `gpt-4o-mini` RAG and `llama3.2:3b` RAG |

All cross-model comparison tables use `pilot_40 (n = 40)`. The `gpt-4o-mini` and `llama3.2:3b` RAG runs were executed on `benchmark_200` and then filtered to the `pilot_40` IDs for fair pilot-scale comparison.

## Output Files

| File | Model | Condition | n/run |
|---|---|---|---|
| `outputs/closed_model_outputs.json` | gpt-4o | Baseline | 40 |
| `outputs/rag_closed_pilot_40_outputs.json` | gpt-4o | RAG | 40 |
| `outputs/gpt4omini_baseline_outputs.json` | gpt-4o-mini | Baseline | 40 |
| `outputs/rag_gpt4omini_outputs.json` | gpt-4o-mini | RAG | 200 (`pilot_40`-filterable) |
| `outputs/local_model_outputs.json` | qwen2.5:14b | Baseline | 40 |
| `outputs/rag_local_pilot_40_outputs.json` | qwen2.5:14b | RAG | 40 |
| `outputs/llama32_baseline_outputs.json` | llama3.2:3b | Baseline | 40 |
| `outputs/rag_llama32_outputs.json` | llama3.2:3b | RAG | 200 (`pilot_40`-filterable) |

## Key Results (`pilot_40`, MV Accuracy)

| Model | Baseline | RAG | Delta |
|---|---|---|---|
| gpt-4o | 1.000 | 0.975 | -2.5 pp |
| gpt-4o-mini | 0.800 | 1.000 | +20.0 pp |
| qwen2.5:14b | 0.825 | 1.000 | +17.5 pp |
| llama3.2:3b | 0.475 | 0.825 | +35.0 pp |

## Scripts

| Script | Purpose |
|---|---|
| `scripts/run_pilot.py` | Run baseline evaluation on `pilot_40.json` |
| `scripts/run_rag.py` | Run RAG evaluation on `pilot_40.json` or `benchmark_200.json` |
| `scripts/compute_metrics.py` | Compute metrics from saved output JSON |
| `scripts/gen_final_rapor.py` | Generate the final PDF report |

## Example Commands

Run baseline on the 40-example pilot subset:

```powershell
.\.venv\Scripts\python.exe scripts\run_pilot.py --provider openai --model gpt-4o --runs 3
.\.venv\Scripts\python.exe scripts\run_pilot.py --provider ollama --model qwen2.5:14b --runs 3
```

Run RAG evaluation:

```powershell
.\.venv\Scripts\python.exe scripts\run_rag.py --provider openai --model gpt-4o --data data\pilot_40.json --runs 3
.\.venv\Scripts\python.exe scripts\run_rag.py --provider ollama --model llama3.2:3b --data data\benchmark_200.json --runs 3
```

Compute metrics from saved outputs:

```powershell
.\.venv\Scripts\python.exe scripts\compute_metrics.py --input outputs\closed_model_outputs.json
.\.venv\Scripts\python.exe scripts\compute_metrics.py --input outputs\rag_llama32_outputs.json
```

## Report

`report/final_rapor.pdf` - 20-page final report, Times New Roman, BGK601 rubric-compliant.

## Environment

```text
.\.venv\Scripts\python.exe
```
