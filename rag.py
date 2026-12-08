"""Retrieval: TF-IDF keyword search over paragraphs in data/*.txt."""
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

chunks = [p.strip() for f in sorted(Path(__file__).parent.glob("data/*.txt"))
          for p in f.read_text(encoding="utf-8").split("\n\n") if p.strip()]
if chunks:
    vec = TfidfVectorizer(stop_words="english")
    matrix = vec.fit_transform(chunks)


def retrieve(q, k=3):
    if not chunks:
        return ""
    sims = cosine_similarity(vec.transform([q]), matrix)[0]
    return "\n\n".join(chunks[i] for i in sims.argsort()[::-1][:k] if sims[i] > 0.05)
