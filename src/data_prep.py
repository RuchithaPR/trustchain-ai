import pandas as pd
from sklearn.model_selection import train_test_split

# 1. Load the local copy (no download needed now)
df = pd.read_csv("data/german_credit_raw.csv")

# 2. Drop ethically sensitive columns (a deliberate fairness choice)
df = df.drop(columns=["personal_status", "foreign_worker"])

# 3. Turn the target into numbers: bad = 1 (risky), good = 0
y = (df["class"] == "bad").astype(int)
X = df.drop(columns=["class"])

# 4. One-hot encode all text columns
X = pd.get_dummies(X, dtype=int)

# 5. Split 80% train / 20% test, keeping the good/bad ratio the same in both
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 6. Save the prepared data
X_train.to_csv("data/X_train.csv", index=False)
X_test.to_csv("data/X_test.csv", index=False)
y_train.to_csv("data/y_train.csv", index=False)
y_test.to_csv("data/y_test.csv", index=False)

print("Columns after encoding:", X.shape[1])
print("Training rows:", len(X_train), "| Test rows:", len(X_test))
print("Bad-risk share in train:", round(y_train.mean(), 3))
print("Bad-risk share in test: ", round(y_test.mean(), 3))