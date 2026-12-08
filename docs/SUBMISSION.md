# Submission kit

**Technologies:** Python, Groq API, gpt-oss-20b, gpt-oss-120b, Qwen 3.8 27B (verify the model names on Groq's models page), scikit-learn, Streamlit, pandas, matplotlib.

**Problem statement:** Many AI systems send every input through the same model. Simple queries waste time and money, while difficult or risky ones may get too little checking.

**Proposed solution:** NeuroRoute estimates each query's difficulty with a trained classifier plus safety rules and builds a path from a calculator, retrieval, small or large models and a verifier. Easy queries use a cheap two-sample agreement check instead of a verifier. It escalates low-confidence answers, applies a per-query budget, logs cost and latency, and is benchmarked against three fixed pipelines.

## Slides
1. Problem  2. Solution  3. Architecture (README diagram)  4. Routing logic and classifier hold-out accuracy
5. Dashboard screenshot  6. Benchmark: `cost_vs_accuracy.png` and `summary.csv`
7. Limitations  8. Next steps (vision/audio routing, calibration, generated plans)

## Demo video (about 4 minutes)
Problem 30s, architecture 45s, live demo of arithmetic, document and high-risk queries 110s, benchmark 40s, limitations 15s.
