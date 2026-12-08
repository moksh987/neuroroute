"""Confidence layer: a second model scores the answer 0-100 (an opinion, not a calibrated probability)."""
import re
from llm import call


def verify(q, answer):
    r = call("verifier",
             "Rate how likely the answer is correct and complete. "
             "Reply with only a line 'SCORE: n' where n is 0-100.\n\n"
             f"Question: {q}\n\nAnswer: {answer}", max_tokens=1500)
    m = re.search(r"SCORE:\s*(\d+)", r["text"])
    r["confidence"] = min(int(m.group(1)), 100) / 100 if m else 0.0
    return r
