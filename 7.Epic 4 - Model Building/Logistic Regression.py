"""Logistic Regression — Epic 4: Model Building
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import cross_val_score, train_test_split
from utils.data_loader import FEATURE_COLUMNS
from utils.preprocessing import clean_dataset, encode_labels, scale_features

print("=" * 60)
print("Logistic Regression")
print("=" * 60)

df = clean_dataset()
y_encoded, label_encoder = encode_labels(df["label"])
X_scaled, scaler = scale_features(df[FEATURE_COLUMNS], fit=True)

X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
)

model = LogisticRegression(max_iter=2000, random_state=42, solver="lbfgs")
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
cv_scores = cross_val_score(model, X_scaled, y_encoded, cv=5)

print(f"\nTest accuracy:     {accuracy:.4f}")
print(f"CV mean ± std:     {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
print(f"\nClassification Report:\n")
print(classification_report(
    y_test, y_pred,
    target_names=label_encoder.classes_,
    zero_division=0,
))

print("Logistic Regression serves as a baseline linear classifier for crop prediction.")
