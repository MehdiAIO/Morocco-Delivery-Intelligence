"""
Morocco Logistics - ML Pipeline
================================
Dual-task pipeline:
  1. Regression  → Estimated delivery time (minutes)   [DecisionTreeRegressor]
  2. Classification → Reached on Time (0/1)             [DecisionTreeClassifier]
"""

import os
import pickle
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier, plot_tree
from sklearn.metrics import root_mean_squared_error, r2_score, accuracy_score

# ─────────────────────────────────────────────
# 0. Paths
# ─────────────────────────────────────────────
DATA_PATH   = "../data/morocco_logistics_synthetic_dataset_depth7.csv"
MODELS_DIR  = "../models"
DATA_DIR    = "../data"
os.makedirs(MODELS_DIR, exist_ok=True)

# ─────────────────────────────────────────────
# 1. Load data
# ─────────────────────────────────────────────
print("── Loading data ──")
df = pd.read_csv(DATA_PATH, sep=";")
print(f"Shape: {df.shape}")
print(df.head())

# ─────────────────────────────────────────────
# 2. Preprocessing
# ─────────────────────────────────────────────
print("\n── Preprocessing ──")

cat_cols = ["Warehouse_city", "Delivery_city", "Vehicle_type", "Traffic_level", "Weather"]
df_encoded = pd.get_dummies(df, columns=cat_cols)

# Feature / target split
X     = df_encoded.drop(["Estimated_delivery_time_min", "Reached_on_Time"], axis=1)
y_reg = df_encoded["Estimated_delivery_time_min"]
y_clf = df_encoded["Reached_on_Time"]

print(f"Features: {X.shape[1]}  |  Samples: {X.shape[0]}")

# ─────────────────────────────────────────────
# 3. Train / test split
# ─────────────────────────────────────────────
X_train_reg, X_test_reg, y_train_reg, y_test_reg = train_test_split(
    X, y_reg, test_size=0.2, random_state=42
)
X_train_clf, X_test_clf, y_train_clf, y_test_clf = train_test_split(
    X, y_clf, test_size=0.2, random_state=42
)

# ─────────────────────────────────────────────
# 4. Regression — tune max_depth
# ─────────────────────────────────────────────
print("\n── Regression: tuning max_depth ──")

depths       = range(7, 21)
rmse_scores  = []

for depth in depths:
    reg = DecisionTreeRegressor(max_depth=depth, random_state=42)
    reg.fit(X_train_reg, y_train_reg)
    rmse = root_mean_squared_error(y_test_reg, reg.predict(X_test_reg))
    rmse_scores.append(rmse)
    print(f"  depth={depth:2d}  RMSE={rmse:.4f}")

best_depth_reg = list(depths)[rmse_scores.index(min(rmse_scores))]
print(f"\nBest depth (regression): {best_depth_reg}")

# Train final regressor
regressor = DecisionTreeRegressor(max_depth=best_depth_reg, random_state=42)
regressor.fit(X_train_reg, y_train_reg)
y_pred_reg = regressor.predict(X_test_reg)
print(f"R² Score: {r2_score(y_test_reg, y_pred_reg):.4f}")

# Feature importance — Regression
feat_imp_reg = pd.Series(regressor.feature_importances_, index=X_train_reg.columns)
feat_imp_reg.sort_values(ascending=True).tail(10).plot(kind="barh", figsize=(10, 6))
plt.title("Top 10 Features affecting ETA")
plt.tight_layout()
plt.savefig(f"{MODELS_DIR}/feature_importance_regression.png")
plt.show()

# Tree visualisation
plt.figure(figsize=(25, 15))
plot_tree(regressor, feature_names=X_train_reg.columns,
          filled=True, rounded=True, max_depth=3, fontsize=10)
plt.title("Decision Tree Regressor (top 3 levels)")
plt.tight_layout()
plt.savefig(f"{MODELS_DIR}/tree_regressor.png")
plt.show()

# ─────────────────────────────────────────────
# 5. Classification — tune max_depth
# ─────────────────────────────────────────────
print("\n── Classification: tuning max_depth ──")

depths     = range(3, 21)
acc_scores = []

for depth in depths:
    clf = DecisionTreeClassifier(max_depth=depth, random_state=42)
    clf.fit(X_train_clf, y_train_clf)
    acc = accuracy_score(y_test_clf, clf.predict(X_test_clf))
    acc_scores.append(acc)
    print(f"  depth={depth:2d}  Accuracy={acc:.4f}")

best_depth_clf = list(depths)[acc_scores.index(max(acc_scores))]
print(f"\nBest depth (classification): {best_depth_clf}")

# Train final classifier
classifier = DecisionTreeClassifier(max_depth=best_depth_clf, random_state=42)
classifier.fit(X_train_clf, y_train_clf)
y_pred_clf = classifier.predict(X_test_clf)
print(f"Accuracy: {accuracy_score(y_test_clf, y_pred_clf):.4f}")

# Feature importance — Classification
feat_imp_clf = pd.Series(classifier.feature_importances_, index=X_train_clf.columns)
feat_imp_clf.sort_values(ascending=True).tail(10).plot(kind="barh", figsize=(10, 6))
plt.title("Top 10 Features affecting Arrival On Time")
plt.tight_layout()
plt.savefig(f"{MODELS_DIR}/feature_importance_classification.png")
plt.show()

# Tree visualisation
plt.figure(figsize=(25, 15))
plot_tree(classifier, feature_names=X_train_clf.columns,
          filled=True, rounded=True, max_depth=3, fontsize=10)
plt.title("Decision Tree Classifier (top 3 levels)")
plt.tight_layout()
plt.savefig(f"{MODELS_DIR}/tree_classifier.png")
plt.show()

# ─────────────────────────────────────────────
# 6. Save models & feature schema
# ─────────────────────────────────────────────
print("\n── Saving artefacts ──")

with open(f"{MODELS_DIR}/tree_regressor.pkl", "wb") as f:
    pickle.dump(regressor, f)
print(f"  Saved → {MODELS_DIR}/tree_regressor.pkl")

with open(f"{MODELS_DIR}/tree_classifier.pkl", "wb") as f:
    pickle.dump(classifier, f)
print(f"  Saved → {MODELS_DIR}/tree_classifier.pkl")

# Save encoded feature schema (empty DataFrame = column names only)
features = pd.DataFrame(columns=df_encoded.columns)
features.to_json(f"{DATA_DIR}/encoded_features.json", index=False)
print(f"  Saved → {DATA_DIR}/encoded_features.json")

print("\n✓ Pipeline complete.")