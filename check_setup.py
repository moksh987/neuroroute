"""Step 2: confirms all three models respond. Run: python check_setup.py"""
from llm import call, MODELS

for role in MODELS:
    r = call(role, "Say hello in five words.")
    print(f"{role:9} {r['model']:22} {r['latency']:.2f}s {r['tokens']} tokens ${r['cost']:.6f} -> {r['text'][:60]!r}")
