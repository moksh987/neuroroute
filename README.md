# NeuroRoute: Self-Optimizing AI Inference Architecture (SNH-AI-02)

NeuroRoute designs a computational path for every query instead of sending everything through one model.

```mermaid
flowchart LR
  Q[Query] --> E[Complexity estimator<br/>trained classifier + safety rules]
  E -->|pure arithmetic| T[Calculator tool]
  E -->|easy| S2[Small model x2<br/>agreement check, no verifier]
  E -->|moderate| S[Small model] --> V
  E -->|high risk| L[Large model] --> V
  E -.->|needs documents| R[TF-IDF retrieval] -.-> S2
  S2 -->|agree| A[Answer]
  S2 -->|disagree| L
  V[Verifier model<br/>different family, score 0-1] -->|>= 0.75| A
  V -->|< 0.75| X[Escalate: large model, then second-opinion merge]
  X --> V
  V -->|budget or still low| H[Answer flagged for human review]
```

## Components
| Component | File |
|---|---|
| Difficulty classifier (TF-IDF + logistic regression) and safety rules | `classifier.py`, `estimator.py` |
| Router, conditional verification, escalation, budget limit, response cache | `router.py` |
| Three LLMs (small, large, verifier) with cost and latency tracking | `llm.py` |
| Retrieval over `data/*.txt` | `rag.py` |
| Calculator tool | `tools.py` |
| Verifier confidence | `verifier.py` |
| Dashboard | `app.py` |
| Benchmark: 4 systems on identical queries | `benchmark.py` |
| Answer marking (normalises number, LaTeX and subscript formatting) | `grading.py` |
| Re-marks an existing `results.csv` without API calls | `regrade.py` |

## Run
```bash
python -m venv .venv && .venv\Scripts\activate      # Mac: python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env                               # Mac: cp .env.example .env ; add GROQ_API_KEY
python check_setup.py                                # all three models should reply
python train_classifier.py                           # hold-out accuracy and confusion matrix
streamlit run app.py                                 # dashboard
python benchmark.py 4                                # quick trial, then: python benchmark.py
```
`MOCK_LLM=1` in `.env` runs everything offline with fake replies. Mock output files are prefixed `mock_` and are not real results.

## Benchmark design
Systems compared on the same 60 queries (arithmetic, fact, easy, reasoning, document, high_risk): **always-small**, **always-large**, **large+verifier** (same large answer plus a verifier call), and **NeuroRoute** (cache off). Document queries get the same retrieved context in every system. Latency is the sum of model-call times, excluding rate-limit sleeps and retries. Outputs: `results.csv`, `summary.csv`, `summary_by_category.csv`, `cost_vs_accuracy.png`. Use `--repeats 3` for mean and spread if your API quota allows.

## Results
Real run on the Groq API: 60 queries, 1 repeat, 0 skipped queries, cache off.

| System | Accuracy | Cost per query (USD) | Model latency (s) | Tokens | Verifier calls per query |
|---|---|---|---|---|---|
| always-small | 1.00 | 0.00004 | 0.54 | 149 | 0 |
| always-large | 1.00 | 0.00008 | 0.51 | 157 | 0 |
| large+verifier | 1.00 | 0.00021 | 0.67 | 287 | 1.00 |
| **NeuroRoute** | 1.00 | 0.00011 | 0.62 | 240 | 0.42 |

NeuroRoute escalated 4 of 60 queries (6.7%).

**What the results show.** Against the fully verified baseline (large model + verifier), NeuroRoute reaches the same accuracy at about half the cost (0.00011 vs 0.00021 USD per query), with about 16% fewer tokens, about 7% lower latency and about 58% fewer verifier calls. The savings come from sending arithmetic to a calculator and skipping the verifier on easy queries when two small-model samples agree.

**What the results do not show.** NeuroRoute is not the cheapest system: always-small and always-large cost less, and always-large is faster, because NeuroRoute adds checking. All four systems score 100% on this test set, so it shows no accuracy advantage. The claim is checked answers at lower cost than always verifying, not lowest cost overall.

Evidence files: `results.csv` (per-query answers and metrics), `summary.csv`, `summary_by_category.csv`, `cost_vs_accuracy.png`.

## Grading note
After the first full run, 9 answers were marked wrong because of formatting only (for example "4 410", "H₂O", `\frac{1}{8}`, and "seven" for 7). All were correct answers. The marking rules in `grading.py` were then updated to normalise these variants, and the existing results were re-marked with `regrade.py` (no new API calls). The marking rules were changed after seeing these failures. The pre-fix file is kept as `results_before_regrade.csv`.

## Honest limitations
- Text only. Vision and audio routing are not implemented.
- Single run of 60 queries, so no spread is reported. The test set is fairly easy, which is why every system reaches 100%.
- Verifier scores are a model's opinion, not calibrated probabilities, and are nearly always 1.00. Easy-path confidence is an agreement score between two samples, not a probability.
- Answers are checked by text match. The high_risk rubric is crude (yes/no or keyword), so marks were spot-checked by hand.
- Safety rules can miss high-risk queries: a paracetamol dose question was routed as easy and skipped the verifier (the answer was correct).
- The verifier does not catch outdated references: an arrest-procedure answer gave the right 24-hour limit but cited CrPC s.57 (now BNSS s.58) and was scored 1.00.
- The classifier is trained on about 128 hand-written queries; its hold-out set has only 26. Router level on the benchmark queries is not perfect: two document questions were sent to the high-risk path, which cost extra.
- Costs are estimates from list prices. Results depend on Groq's models and rate limits at run time.
- Not built: calibration analysis, parallel high-risk models, generated plan objects, budget prediction.