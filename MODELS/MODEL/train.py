import pandas as pd
import os
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pickle
import warnings
import numpy as np
warnings.filterwarnings('ignore')

def load_csv_files(folder_path, file_pattern=None):
    """Load and concatenate CSV files from a folder."""
    if not os.path.isdir(folder_path):
        raise FileNotFoundError(f"Folder not found: {folder_path}")
    
    files = [f for f in os.listdir(folder_path) if f.endswith(".csv")]
    if file_pattern:
        files = [f for f in files if file_pattern in f]
    
    if not files:
        raise FileNotFoundError(f"No CSV files found in {folder_path}")
    
    print(f"Loading {len(files)} files from {folder_path}...")
    dataframes = []
    for f in files:
        filepath = os.path.join(folder_path, f)
        try:
            df = pd.read_csv(filepath)
            dataframes.append(df)
            print(f"  ✓ Loaded {f} ({len(df)} rows)")
        except Exception as e:
            print(f"  ✗ Error loading {f}: {e}")
    
    if not dataframes:
        raise ValueError(f"No valid CSV files loaded from {folder_path}")
    
    return pd.concat(dataframes, ignore_index=True)

# -----------------------------
# 1. Setup paths
# -----------------------------
base_dir = os.path.dirname(os.path.abspath(__file__))
ai_folder = os.path.join(base_dir, "ai")
human_folder = os.path.join(base_dir, "human")
model_dir = os.path.join(base_dir, "model")

print("=" * 60)
print("AI vs Human Keystroke Classification Training")
print("=" * 60)

# -----------------------------
# 2. Load AI data
# -----------------------------
print("\n[1/6] Loading AI data...")
df_ai = load_csv_files(ai_folder)
df_ai['label'] = 'ai'  # Ensure label is set
print(f"Total AI samples: {len(df_ai)}")

# -----------------------------
# 3. Load Human data
# -----------------------------
print("\n[2/6] Loading Human data...")
df_human = load_csv_files(human_folder, file_pattern="_aggregated")
df_human['label'] = 'human'  # Ensure label is set
print(f"Total Human samples: {len(df_human)}")

# -----------------------------
# 4. Combine datasets
# -----------------------------
print("\n[3/6] Combining datasets...")
df = pd.concat([df_ai, df_human], ignore_index=True)
print(f"Combined dataset: {len(df)} total rows")
print(f"Class distribution:\n{df['label'].value_counts()}")

# -----------------------------
# 5. Prepare features
# -----------------------------
print("\n[4/6] Preparing features...")

# Columns to exclude from features
exclude_cols = ["subject", "sessionIndex", "rep", "label"]
available_exclude = [col for col in exclude_cols if col in df.columns]
features = [c for c in df.columns if c not in exclude_cols]

print(f"Feature columns: {len(features)}")
print(f"Excluded columns: {available_exclude}")

# Check for missing values
missing_before = df[features].isnull().sum().sum()
print(f"\nMissing values before handling: {missing_before}")

# Show which columns have the most missing values
missing_by_col = df[features].isnull().sum()
top_missing = missing_by_col[missing_by_col > 0].sort_values(ascending=False).head(10)
if len(top_missing) > 0:
    print("\nTop columns with missing values:")
    for col, count in top_missing.items():
        pct = (count / len(df)) * 100
        print(f"  {col}: {count} ({pct:.1f}%)")

# Handle missing values - fill with median for numeric columns
print("\nFilling missing values with median...")
for col in features:
    if df[col].dtype in ['float64', 'int64']:
        median_val = df[col].median()
        df[col].fillna(median_val, inplace=True)
    else:
        # For non-numeric columns, fill with mode or a placeholder
        mode_val = df[col].mode()[0] if not df[col].mode().empty else 'unknown'
        df[col].fillna(mode_val, inplace=True)

# Drop rows where label is missing (should be none after we set them)
df_clean = df.dropna(subset=["label"])
missing_after = df_clean[features].isnull().sum().sum()
print(f"Missing values after handling: {missing_after}")
print(f"Rows after cleaning: {len(df_clean)}")

if len(df_clean) == 0:
    raise ValueError("No valid rows remaining after cleaning!")

X = df_clean[features]
y = df_clean["label"]

# -----------------------------
# 6. Split data
# -----------------------------
print("\n[5/6] Splitting data (80% train, 20% test)...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Training set: {len(X_train)} samples")
print(f"  - AI: {sum(y_train == 'ai')}")
print(f"  - Human: {sum(y_train == 'human')}")
print(f"Test set: {len(X_test)} samples")
print(f"  - AI: {sum(y_test == 'ai')}")
print(f"  - Human: {sum(y_test == 'human')}")

# -----------------------------
# 7. Train with GridSearch
# -----------------------------
print("\n[6/6] Training Random Forest with GridSearch...")
print("This may take several minutes...\n")

param_grid = {
    "n_estimators": [100, 200, 300],
    "max_depth": [None, 10, 20],
    "min_samples_split": [2, 5, 10],
    "min_samples_leaf": [1, 2, 4],
    "max_features": ["sqrt", "log2"]
}

rf = RandomForestClassifier(random_state=42, n_jobs=-1)
grid_search = GridSearchCV(
    rf, param_grid, cv=5, n_jobs=-1, 
    scoring="accuracy", verbose=1
)
grid_search.fit(X_train, y_train)

best_rf = grid_search.best_estimator_

# -----------------------------
# 8. Evaluate
# -----------------------------
print("\n" + "=" * 60)
print("MODEL EVALUATION")
print("=" * 60)

y_pred = best_rf.predict(X_test)

print("\nBest Parameters:")
for param, value in grid_search.best_params_.items():
    print(f"  {param}: {value}")

print(f"\nCross-validation Score: {grid_search.best_score_:.4f}")
print(f"Test Accuracy: {accuracy_score(y_test, y_pred):.4f}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("Confusion Matrix:")
cm = confusion_matrix(y_test, y_pred)
print(cm)
print(f"\n  True Negatives: {cm[0][0]}")
print(f"  False Positives: {cm[0][1]}")
print(f"  False Negatives: {cm[1][0]}")
print(f"  True Positives: {cm[1][1]}")

# Feature importance
feature_importance = pd.DataFrame({
    'feature': features,
    'importance': best_rf.feature_importances_
}).sort_values('importance', ascending=False)

print("\nTop 10 Most Important Features:")
print(feature_importance.head(10).to_string(index=False))

# -----------------------------
# 9. Save Model
# -----------------------------
os.makedirs(model_dir, exist_ok=True)
model_path = os.path.join(model_dir, "random_forest_model.pkl")

# Save both the model and the feature list
model_data = {
    'model': best_rf,
    'features': features,
    'best_params': grid_search.best_params_,
    'test_accuracy': accuracy_score(y_test, y_pred)
}

with open(model_path, 'wb') as f:
    pickle.dump(model_data, f)

print(f"\n✓ Model saved to: {model_path}")
print("\n" + "=" * 60)
print("Training Complete!")
print("=" * 60)