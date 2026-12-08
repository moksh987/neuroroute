import os
import pandas as pd
import streamlit as st
from router import run, THRESHOLD

st.set_page_config(page_title="NeuroRoute", layout="wide")
st.title("NeuroRoute")
st.caption(f"Adaptive inference routing. Escalation threshold: {THRESHOLD}")
q = st.text_area("Query")
if st.button("Run") and q.strip():
    with st.spinner("Routing..."):
        r = run(q)
    st.write(r["answer"])
    a, b, c, d = st.columns(4)
    a.metric("Latency (s)", r["latency"])
    b.metric("Cost (USD)", f"{r['cost']:.6f}")
    c.metric("Confidence", f"{r['confidence']:.2f}")
    d.metric("Tokens", r["tokens"])
    st.graphviz_chart("digraph{rankdir=LR;" + "->".join(
        f'"{i+1}. {s}"' for i, s in enumerate(r["path"].split(" > "))) + "}")
    st.caption(f"Difficulty: {r['level']} ({r['score']}) | Why: {r['reasons']} | Stopped: {r['stop_reason']} | "
               f"Verifier calls: {r['verifier_calls']} | Cached: {r['cached']}")
    pd.DataFrame([r]).to_csv("logs.csv", mode="a", index=False, header=not os.path.exists("logs.csv"))

if os.path.exists("logs.csv"):
    df = pd.read_csv("logs.csv")
    st.subheader("History")
    st.dataframe(df[["query", "level", "path", "latency", "cost", "confidence", "stop_reason"]])
    st.bar_chart(df.groupby("level")["latency"].mean())
if os.path.exists("results.csv"):
    st.subheader("Benchmark: router vs fixed large-model pipeline")
    res = pd.read_csv("results.csv")
    st.dataframe(res.groupby("system")[["correct", "latency", "cost", "tokens"]].mean())
    st.dataframe(res.groupby(["category", "system"])[["correct", "latency", "cost"]].mean())
    if os.path.exists("cost_vs_accuracy.png"):
        st.image("cost_vs_accuracy.png")
