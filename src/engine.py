import pandas as pd
import joblib

# Load the saved model and the test data
forest = joblib.load("models/forest.joblib")
X_test = pd.read_csv("data/X_test.csv")
y_test = pd.read_csv("data/y_test.csv").squeeze()

# Predict probability of default for the first 8 test applicants
probs = forest.predict_proba(X_test)[:, 1]

print(f"{'#':>2} | {'P(bad)':>6} | {'Model says':>10} | {'Reality':>7}")
print("-" * 36)
for i in range(8):
    says = "REJECT" if probs[i] >= 0.5 else "APPROVE"
    real = "bad" if y_test[i] == 1 else "good"
    print(f"{i:>2} | {probs[i]:>6.2f} | {says:>10} | {real:>7}")

    from sklearn.metrics import confusion_matrix

pred = (probs >= 0.5).astype(int)
tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
print()
print("Of 200 test applicants:")
print(f"  Correctly approved (good, approved): {tn}")
print(f"  Wrongly rejected   (good, rejected): {fp}")
print(f"  Wrongly approved   (bad, approved):  {fn}  <- costly: a defaulted loan")
print(f"  Correctly rejected (bad, rejected):  {tp}")

# How accuracy changes with confidence
conf = abs(probs - 0.5) * 2          # 0 = coin flip, 1 = fully sure
for low, high in [(0.0, 0.2), (0.2, 0.4), (0.4, 1.01)]:
    mask = (conf >= low) & (conf < high)
    if mask.sum() > 0:
        acc = (pred[mask] == y_test[mask]).mean()
        print(f"  Confidence {low:.1f}-{min(high,1.0):.1f}: {mask.sum():>3} applicants, accuracy {acc:.2f}")
import time
one = X_test.iloc[[0]]
start = time.perf_counter()
for _ in range(100):
    forest.predict_proba(one)
latency_ms = (time.perf_counter() - start) / 100 * 1000
print(f"Average prediction latency: {latency_ms:.1f} ms")