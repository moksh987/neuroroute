"""Complexity estimator: arithmetic rule -> tool; high-risk rule -> high; otherwise the learned classifier."""
import re
from classifier import predict

HIGH_RISK = (r"\b(diagnos\w*|dosage|medicine|medication|antibiotics?|overdose|poison\w*|prescri\w+|stroke|legal|lawsuit|arrest\w*|"
             r"invest\w*|loan|security breach|vulnerabilit\w*|production (server|system|database|deployment|outage|environment)|allergic)\b")
REASONING = r"\b(why|prove|design|compare|analy[sz]e|debug|optimi[sz]e|trade-?offs?|step by step)\b"
DOCS = r"\b(handbook|policy|policies|according to|our (company|team|office|handbook|policy))\b"
MATH = r"^[\s\d\.\+\-\*/\(\)%]+$"
ORDER = {"easy": 0, "moderate": 1, "high": 2}


def extract_math(q):
    expr = re.sub(r"(?i)^(what is|calculate|compute|evaluate)\s+", "", q.strip()).rstrip("?= .")
    return expr if re.match(MATH, expr) and re.search(r"\d\s*[\+\-\*/%]", expr) else None


def rule_level(q):
    low = q.lower()
    score, reasons = 0.0, []
    if len(q.split()) > 30:
        score += 0.3; reasons.append("long query")
    hits = len(re.findall(REASONING, low))
    if hits:
        score += min(0.3 * hits, 0.6); reasons.append("needs reasoning")
    if re.search(HIGH_RISK, low):
        score += 0.7; reasons.append("high-risk topic")
    level = "high" if score >= 0.6 else "moderate" if score >= 0.3 else "easy"
    return level, score, reasons


def estimate(q):
    if extract_math(q):
        return {"level": "tool", "score": 0.0, "reasons": ["pure arithmetic"]}
    level, score, reasons = rule_level(q)
    probs = predict(q)
    if probs:
        ml_level = max(probs, key=probs.get)
        score = probs["moderate"] * 0.5 + probs["high"]
        reasons.append(f"classifier: {ml_level} ({probs[ml_level]:.2f})")
        # rules keep a safety floor for risky topics; otherwise trust the learned classifier
        level = "high" if "high-risk topic" in reasons else ml_level
    if re.search(DOCS, q.lower()):
        reasons.append("needs documents")
        if level == "easy":
            level = "moderate"
    return {"level": level, "score": round(min(score, 1.0), 2), "reasons": reasons}
