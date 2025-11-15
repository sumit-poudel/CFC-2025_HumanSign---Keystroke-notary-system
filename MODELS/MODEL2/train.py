import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pickle
import os

# --- Paths ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Prefer the CSV next to the script; fallback to dataset/ subfolder if present
CSV_FILENAME = "ai_human_content_detection_dataset.csv"
DATASET_PATH_CANDIDATES = [
    os.path.join(BASE_DIR, CSV_FILENAME),
    os.path.join(BASE_DIR, "dataset", CSV_FILENAME),
]
DATASET_PATH = next((p for p in DATASET_PATH_CANDIDATES if os.path.exists(p)), DATASET_PATH_CANDIDATES[0])

MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "human_ai_model.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "vectorizer.pkl")

# --- Step 1: Load Dataset ---
# The CSV should have at least two columns: 'text' and 'label' (label = 'human' or 'ai')
if not os.path.exists(DATASET_PATH):
    raise FileNotFoundError(f"Dataset file not found. Tried: {DATASET_PATH_CANDIDATES}")
df = pd.read_csv(DATASET_PATH)
print(f"Dataset Loaded from {DATASET_PATH}: {df.shape[0]} rows")

# Optional: shuffle dataset
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# --- Step 2: Split Dataset ---
X_train, X_test, y_train, y_test = train_test_split(
    df['text_content'], df['label'], test_size=0.2, random_state=42
)

# --- Step 3: TF-IDF Vectorization ---
vectorizer = TfidfVectorizer(max_features=5000, stop_words='english')
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# --- Step 4: Train Random Forest Classifier ---
clf = RandomForestClassifier(n_estimators=200, random_state=42)
clf.fit(X_train_vec, y_train)

# --- Step 5: Evaluate Model ---
y_pred = clf.predict(X_test_vec)
print("Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))
print("\nConfusion Matrix:\n", confusion_matrix(y_test, y_pred))

# --- Step 6: Save Model & Vectorizer ---
os.makedirs(MODEL_DIR, exist_ok=True)
with open(MODEL_PATH, "wb") as f:
    pickle.dump(clf, f)

with open(VECTORIZER_PATH, "wb") as f:
    pickle.dump(vectorizer, f)

print(f"Model saved to {MODEL_PATH}")
print(f"Vectorizer saved to {VECTORIZER_PATH}")

# --- Step 7: Prediction Function ---
def predict_text(text):
    text_vec = vectorizer.transform([text])
    return clf.predict(text_vec)[0]

# Example usage
sample_text = "This is an example text to test the AI detector."
print("Prediction:", predict_text(sample_text))
