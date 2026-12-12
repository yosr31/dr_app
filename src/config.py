"""Central configuration: paths, labels and project metadata."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MODELS_DIR = ROOT / "models"
SAMPLE_IMAGES_DIR = DATA_DIR / "sample_images"

# The notebook reads "diabetic_retinopathy.xlsx"; a CSV export of the same file also works.
DATASET_CANDIDATES = [
    DATA_DIR / "diabetic_retinopathy.xlsx",
    DATA_DIR / "diabetic_retinopathy.csv",
]
MODEL_PATH = MODELS_DIR / "best_model.joblib"
METRICS_PATH = MODELS_DIR / "metrics.json"
HISTORY_PATH = DATA_DIR / "prediction_history.csv"

# ---- ML constants copied from the notebook (do not change) ----
RANDOM_STATE = 42
TARGET = "Class"
FINAL_MODEL = "Logistic Regression"
MODEL_ORDER = ["Logistic Regression", "KNN", "Decision Tree (ID3)"]
CLASS_LABELS = {0: "No diabetic retinopathy", 1: "Diabetic retinopathy detected"}

# ---- Branding ----
APP_NAME = "RetinaScope"
APP_TAGLINE = "Diabetic retinopathy screening assistant"

# Fill these in for the About page credits.
PROJECT_CREDITS = {
    "course": "",       # e.g. "Artificial Intelligence"
    "institution": "",  # e.g. "Your university"
    "supervisor": "",
}
TEAM = [
    # {"name": "Your Name", "role": "Model development"},
]

DISCLAIMER = (
    "Educational AI project. This tool is not a medical device and does not provide a "
    "medical diagnosis. Always consult a qualified eye-care professional."
)
