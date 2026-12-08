"""Model access layer: one function, call(role, prompt), for every model."""
import hashlib, os, time
from dotenv import load_dotenv

load_dotenv()
MOCK = os.environ.get("MOCK_LLM") == "1"

MODELS = {
    "small": os.environ.get("MODEL_SMALL", "openai/gpt-oss-20b"),
    "large": os.environ.get("MODEL_LARGE", "openai/gpt-oss-120b"),
    "verifier": os.environ.get("MODEL_VERIFIER", "qwen/qwen3.8-27b"),
}
# USD per 1M tokens (input, output), from Groq's models page, 5 Dec 2026
PRICES = {
    "openai/gpt-oss-20b": (0.17, 0.36),
    "openai/gpt-oss-120b": (0.33, 0.71),
    "qwen/qwen3.8-27b": (0.80, 4.00),
}
DEFAULT_PRICE = (0.5, 1.0)
_client = None


def _price(model, usage_in, usage_out):
    pin, pout = PRICES.get(model, DEFAULT_PRICE)
    return (usage_in * pin + usage_out * pout) / 1e6


def _mock(role, prompt):
    h = int(hashlib.md5(prompt.encode()).hexdigest(), 16)
    if role == "verifier" and "SCORE" in prompt:
        text = f"SCORE: {55 + h % 45}"
    else:
        text = f"[mock {role} answer]"
    tin, tout = len(prompt.split()), len(text.split())
    return {"text": text, "model": MODELS[role], "latency": 0.01,
            "tokens": tin + tout, "cost": _price(MODELS[role], tin, tout)}


def call(role, prompt, max_tokens=2048, temperature=0.2):
    if MOCK:
        return _mock(role, prompt)
    global _client
    if _client is None:
        from groq import Groq
        _client = Groq(api_key=os.environ["GROQ_API_KEY"])
    from groq import RateLimitError, BadRequestError
    model = MODELS[role]
    kwargs = dict(model=model, messages=[{"role": "user", "content": prompt}],
                  max_completion_tokens=max_tokens, temperature=temperature)
    if model.startswith("openai/gpt-oss"):
        kwargs["reasoning_effort"] = "low"   # keeps hidden reasoning from eating the token budget
    for attempt in range(5):
        try:
            start = time.perf_counter()
            r = _client.chat.completions.create(**kwargs)
            break
        except BadRequestError:
            if "reasoning_effort" in kwargs:   # parameter not accepted: retry without it
                kwargs.pop("reasoning_effort")
                continue
            raise
        except RateLimitError:
            if attempt == 4:
                raise
            time.sleep(20)
    u = r.usage
    return {
        "text": (r.choices[0].message.content or "").split("</think>")[-1].strip(),
        "model": model,
        "latency": time.perf_counter() - start,
        "tokens": u.total_tokens,
        "cost": _price(model, u.prompt_tokens, u.completion_tokens),
    }
