import time
import joblib
import pandas as pd
from src.explain import shap_by_field

forest = joblib.load("models/forest.joblib")
X = pd.read_csv("data/X_test.csv")

shap_by_field(forest, X.iloc[:1])  # warm-up, not timed

# Prediction only (Day 1 number, for comparison)
t = []
for i in range(50):
    s = time.perf_counter()
    forest.predict_proba(X.iloc[[i]])
    t.append(time.perf_counter() - s)
print(f"Prediction only:        {sum(t)/len(t)*1000:.1f} ms per applicant")

# Prediction + SHAP explanation
t = []
for i in range(50):
    s = time.perf_counter()
    forest.predict_proba(X.iloc[[i]])
    shap_by_field(forest, X.iloc[[i]])
    t.append(time.perf_counter() - s)
print(f"Prediction + SHAP:      {sum(t)/len(t)*1000:.1f} ms per applicant")
