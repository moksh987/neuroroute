"""Re-marks an existing results.csv with the current grading rules (NO API calls) and rebuilds the summaries and chart.
Usage: python regrade.py [results.csv]"""
import shutil, sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from grading import correct

path = Path(sys.argv[1] if len(sys.argv) > 1 else "results.csv")
prefix = path.name[: -len("results.csv")]
df = pd.read_csv(path)
expected = pd.read_csv("data/tests.csv", dtype=str).set_index("query")["expected"].to_dict()
shutil.copy(path, path.with_name(prefix + "results_before_regrade.csv"))
old = df["correct"].astype(float).copy()
df["correct"] = [float(correct(a, expected[q])) for a, q in zip(df["answer"].fillna(""), df["query"])]
changed = df[df["correct"] != old]
print(f"Marks changed: {len(changed)}")
if len(changed):
    print(changed[["system", "query", "correct"]].to_string())
df.to_csv(path, index=False)

metrics = ["correct", "latency", "cost", "tokens", "verifier_calls", "escalation_rate"]
ORDER = ["always-small", "always-large", "large+verifier", "neuroroute"]


def summarize(cols):
    per_run = df.groupby(cols + ["run"])[metrics].mean().reset_index()
    g = per_run.groupby(cols)[metrics]
    out = pd.concat([g.mean(), g.std().add_suffix("_std"), df.groupby(cols).size().rename("n_rows")], axis=1)
    return out.reset_index()


overall, by_cat = summarize(["system"]), summarize(["category", "system"])
overall["system"] = pd.Categorical(overall["system"], ORDER); overall = overall.sort_values("system")
overall.to_csv(path.with_name(prefix + "summary.csv"), index=False)
by_cat.to_csv(path.with_name(prefix + "summary_by_category.csv"), index=False)

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for a, xcol, xl in [(ax[0], "cost", "mean cost per query (USD)"), (ax[1], "latency", "mean model latency per query (s)")]:
    for _, r_ in overall.iterrows():
        a.errorbar(r_[xcol], r_["correct"], fmt="o")
        a.annotate(r_["system"], (r_[xcol], r_["correct"]), textcoords="offset points", xytext=(6, 6), fontsize=8)
    a.set_xlabel(xl); a.set_ylabel("accuracy"); a.set_ylim(0, 1.05); a.grid(alpha=.3)
fig.suptitle("Accuracy vs cost and latency" + (" (MOCK, not real)" if prefix.startswith("mock") else ""))
fig.tight_layout(); fig.savefig(path.with_name(prefix + "cost_vs_accuracy.png"), dpi=150)

pd.set_option("display.width", 200)
show = ["correct", "latency", "cost", "tokens", "verifier_calls", "escalation_rate", "n_rows"]
print("\nOVERALL"); print(overall.set_index("system")[show].round(5).to_string())
print("\nBY CATEGORY (accuracy)")
print(by_cat.pivot(index="category", columns="system", values="correct").reindex(columns=ORDER).round(2).to_string())
still = df[df["correct"] == 0]
print(f"\nStill marked wrong: {len(still)}")
if len(still):
    print(still.assign(answer=still["answer"].astype(str).str[:80])[["system", "query", "answer"]].to_string())