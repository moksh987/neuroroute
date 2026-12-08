"""Router: estimate -> build path -> execute -> confidence check -> escalate or stop.

Confidence signals:
  tool result   -> exact, no check needed
  easy          -> two cheap samples from the small model; agreement score (no verifier call)
  moderate/high -> verifier model (different family from the answerer) scores the answer
"""
import re, time
from estimator import estimate, extract_math
from llm import call
from rag import retrieve
from tools import calculate
from verifier import verify

THRESHOLD = 0.75        # verifier confidence needed to stop (moderate/high)
AGREE_THRESHOLD = 0.5   # sample agreement needed to stop (easy)
MAX_COST = 0.01         # USD budget per query
# Models tried in order after the first check. Easy queries start with the agreement check, then "large".
PLANS = {"easy": ["large"], "moderate": ["small", "large"], "high": ["large"]}
_cache = {}


def _agree(a, b):
    ta, tb = set(re.findall(r"\w+", a.lower())), set(re.findall(r"\w+", b.lower()))
    return len(ta & tb) / len(ta | tb) if ta and tb else 0.0


def run(q, use_cache=True):
    key = " ".join(q.lower().split())
    if use_cache and key in _cache:
        r = dict(_cache[key])
        r.update(cached=True, latency=0.0, model_latency=0.0, cost=0.0, tokens=0,
                 path="cache hit > " + r["path"])
        return r
    r = _run(q)
    if use_cache and r["stop_reason"] != "error":
        _cache[key] = dict(r)
    return r


def _run(q):
    start = time.perf_counter()
    est = estimate(q)
    steps, calls, error = [f"estimator: {est['level']}"], [], ""

    def done(answer, conf, stop):
        return {"query": q, "answer": answer, "level": est["level"], "score": est["score"],
                "reasons": "; ".join(est["reasons"]), "confidence": conf,
                "path": " > ".join(steps), "stop_reason": stop, "cached": False,
                "latency": round(time.perf_counter() - start, 3),
                "model_latency": round(sum(c["latency"] for c in calls), 3),
                "verifier_calls": sum("confidence" in c for c in calls),
                "cost": sum(c["cost"] for c in calls), "tokens": sum(c["tokens"] for c in calls)}

    if est["level"] == "tool":
        try:
            steps.append("calculator")
            return done(str(calculate(extract_math(q))), 1.0, "exact tool result")
        except (ValueError, SyntaxError, ZeroDivisionError):
            steps.append("calculator failed")
            est["level"] = "easy"

    prompt = q
    if "needs documents" in est["reasons"]:
        context = retrieve(q)
        if context:
            steps.append("retrieval")
            prompt = f"Use this context if relevant.\n\n{context}\n\nQuestion: {q}"

    best, conf, fallback = "", 0.0, ""
    if est["level"] == "easy":                       # cheap signal: do two small samples agree?
        try:
            p = prompt + "\n\nAnswer in one short sentence."
            a1 = call("small", p); calls.append(a1)
            a2 = call("small", p, temperature=0.8); calls.append(a2)
            steps.append("small x2")
            agree = _agree(a1["text"], a2["text"])
            steps.append(f"agree {agree:.2f}")
            if a1["text"] and agree >= AGREE_THRESHOLD:
                return done(a1["text"], round(agree, 2), "samples agree")
            fallback = a1["text"]
        except Exception as e:
            steps.append("small error"); error = str(e)[:120]
        steps.append("escalate")

    for i, role in enumerate(PLANS[est["level"]]):
        if i:
            steps.append("escalate")
        try:
            ans = call(role, prompt); calls.append(ans); steps.append(role)
            check = verify(prompt, ans["text"]); calls.append(check)
        except Exception as e:                      # API error: note it and try the next model
            steps.append(f"{role} error"); error = str(e)[:120]
            continue
        steps.append(f"verify {check['confidence']:.2f}")
        if check["confidence"] >= conf:
            best, conf = ans["text"], check["confidence"]
        if conf >= THRESHOLD:
            return done(best, conf, "confidence met")
        if sum(c["cost"] for c in calls) >= MAX_COST:
            return done(best, conf, "budget reached")

    if est["level"] == "high" and best:             # last resort: second opinion and merge
        try:
            draft = call("verifier", prompt, max_tokens=1500); calls.append(draft)
            final = call("large", f"{prompt}\n\nDraft A: {best}\n\nDraft B: {draft['text']}\n\n"
                         "Resolve any disagreement and give the best final answer."); calls.append(final)
            check = verify(prompt, final["text"]); calls.append(check)
            steps += ["escalate", "second model", "merge", f"verify {check['confidence']:.2f}"]
            best, conf = final["text"], check["confidence"]
        except Exception as e:
            steps.append("merge error"); error = str(e)[:120]
    if not best:
        if fallback:
            return done(fallback, 0.0, "unverified fallback")
        return done(f"Error: {error}", 0.0, "error")
    return done(best, conf, "confidence met" if conf >= THRESHOLD else "needs human review")
