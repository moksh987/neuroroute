"""Difficulty classifier report: stratified 80/20 hold-out split (never trained on) plus 5-fold cross-validation."""
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import cross_val_predict, train_test_split
from classifier import build, DATA

LABELS = ["easy", "moderate", "high"]
df = pd.read_csv(DATA)
train, test = train_test_split(df, test_size=0.2, stratify=df["level"], random_state=42)
model = build().fit(train["query"], train["level"])
pred = model.predict(test["query"])
print(f"HOLD-OUT TEST ({len(test)} queries, {len(train)} used for training)")
print(classification_report(test["level"], pred))
print("Confusion matrix (rows = true, columns = predicted; order:", LABELS, ")")
print(confusion_matrix(test["level"], pred, labels=LABELS))
cv = cross_val_predict(build(), df["query"], df["level"], cv=5)
print(f"\n5-fold cross-validation accuracy on all {len(df)}: {(cv == df['level']).mean():.2f}")
