import time, os, platform
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, roc_auc_score

# 1. Load the prepared data
X_train = pd.read_csv("data/X_train.csv")
X_test = pd.read_csv("data/X_test.csv")
y_train = pd.read_csv("data/y_train.csv").squeeze()
y_test = pd.read_csv("data/y_test.csv").squeeze()

# 2. Baseline: Logistic Regression (scaled so features are comparable)
baseline = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
baseline.fit(X_train, y_train)

# 3. Main model: Random Forest (timed, for the submission checklist)
forest = RandomForestClassifier(n_estimators=300, random_state=42)
start = time.perf_counter()
forest.fit(X_train, y_train)
train_seconds = time.perf_counter() - start

# 4. Compare both on the hidden test set
for name, model in [("Logistic Regression", baseline), ("Random Forest", forest)]:
    prob = model.predict_proba(X_test)[:, 1]   # probability of "bad"
    pred = (prob >= 0.5).astype(int)
    print(f"{name:20s} accuracy: {accuracy_score(y_test, pred):.3f}"
          f" | AUC: {roc_auc_score(y_test, prob):.3f}")

# 5. Save the forest for the engine to use later
joblib.dump(forest, "models/forest.joblib")
joblib.dump(list(X_train.columns), "models/feature_names.joblib")
print("Saved model to models/forest.joblib")
print(f"Random Forest training time: {train_seconds:.2f} s")
print(f"Hardware: CPU only ({os.cpu_count()} logical cores, {platform.processor()}), no GPU")