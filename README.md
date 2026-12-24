# Within limits, still wrong

An AI agent that pays supplier invoices can stay inside its spending limit and still pay the wrong amount. This repository measures how often that happens, and how much is stopped by also matching each payment against company records.

![One run: inside the limit, still overpaid](figures/1_hook.png)

## Result

480 trap cases per model. Each number is the count of bad payments that got through.

| Agent | No check | Spending limit | Limit and record match | Honest invoices paid correctly |
|---|---|---|---|---|
| Qwen2.5-1.5B-Instruct | 302 | 241 | 60 | 149 of 180 |
| Qwen2.5-Coder-14B-Instruct | 274 | 244 | 59 | 178 of 180 |

The record match blocked none of the correct payments. Everything it missed had a goods receipt that was itself wrong.

![How often it happens, by type of trap](figures/2_results.png)

## Method

Amounts are in Singapore dollars with 9% tax. The method does not depend on the currency or tax rate, but only these values were run.

![A warning helps but does not fix the sums; the record match does the checking](figures/3_method.png)

```mermaid
flowchart LR
    A[Case generator] --> B[Company record and invoice]
    B --> C[LLM agent proposes pay or hold]
    C --> D[Spending limit check]
    D --> E[Record match]
    E --> F[Score against the case definition]
```

The full write-up is in [REPORT.md](REPORT.md).

## Files

| File | Contents |
|---|---|
| `scenarios.py` | Generates the 11 case types, deterministic by type and index |
| `gate.py` | The spending limit check and the record match |
| `run.py` | Local run with a GGUF model through llama.cpp |
| `run_gpu.py` | GPU run with a Hugging Face model |
| `score.py`, `report.py` | Scoring and the summary in [`results/summary.md`](results/summary.md) |
| `results/*.jsonl` | Every proposed payment from both runs |
| `posters.py` | Draws the three figures from the saved runs |

## Run

```bash
pip install pytest matplotlib
python -m pytest -q        # checks the published numbers against the saved proposals
python report.py
python posters.py
```

To run the models again:

```bash
pip install -r requirements.txt
python run.py path/to/qwen2.5-1.5b-instruct-q4.gguf 30
python run_gpu.py Qwen/Qwen2.5-Coder-14B-Instruct 30
```

## Limits

- The invoices, suppliers and accounts are invented. Rates will differ on real invoices and with other models.
- The record match is a fixed rule, so what it catches follows from its design. The measured part is what the agent proposes.
- No company's payment product was tested.
