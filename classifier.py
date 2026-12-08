"""Learned difficulty classifier: TF-IDF + logistic regression trained on data/train_data.csv."""
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

DATA = Path(__file__).parent / "data" / "train_data.csv"
_model = None


def build():
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
                         LogisticRegression(C=10, max_iter=1000))


def get_model():
    global _model
    if _model is None and DATA.exists():
        df = pd.read_csv(DATA)
        _model = build().fit(df["query"], df["level"])
    return _model


def predict(q):
    """Returns {'easy': p, 'moderate': p, 'high': p}, or None if there is no training data."""
    m = get_model()
    if m is None:
        return None
    return dict(zip(m.classes_, m.predict_proba([q])[0]))
