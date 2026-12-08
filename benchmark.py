"""Benchmark: 4 systems on identical queries.
  always-small     small model only
  always-large     large model only
  large+verifier   large model, then the verifier model (same large answer, plus verification cost)
  neuroroute       the router (cache off)
Document queries get the same retrieved context in every system.
Latency = sum of model-call times (rate-limit sleeps and retries excluded) for every system.

Usage: python benchmark.py [n_queries] [pause_seconds] [--repeats R]
   e.g. python benchmark.py 4          quick trial
        python benchmark.py            full run, 1 repeat
        python benchmark.py 0 8 --repeats 3   3 repeats (needs enough API quota)
"""
import argparse, re, time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import llm
from llm import call
from router import run
from verifier import verify
from estimator import DOCS
from grading import correct
from rag import retrieve

ap = argparse.ArgumentParser()
ap.add_argument("n", nargs="?", type=int, default=0, help="first N queries (0 = all)")
ap.add_argument("pause", nargs="?", type=float, default=5, help="seconds to wait between queries")
ap.add_argument("--repeats", type=int, default=1)
args = ap.parse_args()
PREFIX = "mock_" if llm.MOCK else ""
if llm.MOCK:
    print("*** MOCK MODE: fake model answers. These numbers are NOT real performance. ***")


def with_context(q):                       # same retrieval for every system
    if re.search(DOCS, q.lower()):
        ctx = retrieve(q)
        if ctx:
            return f"Use this context if relevant.\n\n{ctx}\n\nQuestion: {q}"
    return q


def row(system, rep, t, ans, latency, cost, tokens, **extra):
    d = {"system": system, "run": rep, "category": t["category"], "query": t["query"], "answer": ans,
         "latency": latency, "cost": cost, "tokens": tokens, "correct": float(correct(ans, t["expected"])),
         "escalation_rate": np.nan, "verifier_calls": 0, "level": "", "path": ""}
    d.update(extra)
    return d


tests = pd.read_csv("data/tests.csv", dtype=str)
if args.n:
    tests = tests.head(args.n)
rows, skipped = [], 0
for rep in range(1, args.repeats + 1):
    for i, t in tests.iterrows():
        q, p = t["query"], with_context(t["query"])
        try:
            s = call("small", p)
            L = call("large", p)
            v = verify(p, L["text"])
            r = run(q, use_cache=False)
            if r["stop_reason"] == "error":
                raise RuntimeError(r["answer"])
        except Exception as e:             # skip the query for ALL systems so comparisons stay fair
            skipped += 1
            print(f"run {rep} query {i + 1}: skipped ({str(e)[:80]})")
            time.sleep(args.pause)
            continue
        rows += [
            row("always-small", rep, t, s["text"], s["latency"], s["cost"], s["tokens"]),
            row("always-large", rep, t, L["text"], L["latency"], L["cost"], L["tokens"]),
            row("large+verifier", rep, t, L["text"], L["latency"] + v["latency"], L["cost"] + v["cost"],
                L["tokens"] + v["tokens"], verifier_calls=1),
            row("neuroroute", rep, t, r["answer"], r["model_latency"], r["cost"], r["tokens"],
                escalation_rate=float("escalate" in r["path"]), verifier_calls=r["verifier_calls"],
                level=r["level"], path=r["path"]),
        ]
        pd.DataFrame(rows).to_csv(f"{PREFIX}results.csv", index=False)
        print(f"run {rep} | {i + 1}/{len(tests)} | {r['path']}")
        time.sleep(args.pause)

df = pd.DataFrame(rows)
if df.empty:
    raise SystemExit("No rows recorded. Check your API key and rate limits.")
metrics = ["correct", "latency", "cost", "tokens", "verifier_calls", "escalation_rate"]
ORDER = ["always-small", "always-large", "large+verifier", "neuroroute"]


def summarize(cols):
    per_run = df.groupby(cols + ["run"])[metrics].mean().reset_index()
    g = per_run.groupby(cols)[metrics]
    out = pd.concat([g.mean(), g.std().add_suffix("_std"), df.groupby(cols).size().rename("n_rows")], axis=1)
    return out.reset_index()


overall, by_cat = summarize(["system"]), summarize(["category", "system"])
overall["system"] = pd.Categorical(overall["system"], ORDER); overall = overall.sort_values("system")
overall.to_csv(f"{PREFIX}summary.csv", index=False)
by_cat.to_csv(f"{PREFIX}summary_by_category.csv", index=False)

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for a, xcol, xl in [(ax[0], "cost", "mean cost per query (USD)"), (ax[1], "latency", "mean model latency per query (s)")]:
    for _, r_ in overall.iterrows():
        a.errorbar(r_[xcol], r_["correct"], yerr=None if np.isnan(r_["correct_std"]) else r_["correct_std"],
                   fmt="o", capsize=3)
        a.annotate(r_["system"], (r_[xcol], r_["correct"]), textcoords="offset points", xytext=(6, 6), fontsize=8)
    a.set_xlabel(xl); a.set_ylabel("accuracy"); a.set_ylim(0, 1.05); a.grid(alpha=.3)
fig.suptitle("Accuracy vs cost and latency" + (" (MOCK, not real)" if llm.MOCK else ""))
fig.tight_layout(); fig.savefig(f"{PREFIX}cost_vs_accuracy.png", dpi=150)

pd.set_option("display.width", 200)
show = ["correct", "latency", "cost", "tokens", "verifier_calls", "escalation_rate", "n_rows"]
print(f"\nOVERALL (repeats={args.repeats}, skipped queries={skipped})")
print(overall.set_index("system")[show].round(5).to_string())
print("\nBY CATEGORY (accuracy / cost / latency)")
print(by_cat.pivot(index="category", columns="system", values="correct").reindex(columns=ORDER).round(2).to_string())
print(by_cat.pivot(index="category", columns="system", values="cost").reindex(columns=ORDER).round(6).to_string())
print("\nRouter levels:\n" + df[df.system == "neuroroute"]["level"].value_counts().to_string())
print("\nChecks: accuracy marks are text matches (high_risk uses a crude keyword rubric); confirm by hand in results.csv.")