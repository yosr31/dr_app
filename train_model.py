"""One-time training script.

Reproduces the notebook (AI_ProjectLR.ipynb) step by step:
  1. load + clean the dataset         2. stratified 70/15/15 split (random_state=42)
  3. hyper-parameter check            4. train the three final models
  5. evaluate on the test set         6. save Logistic Regression as the final model

Outputs
  models/best_model.joblib   same dict layout as the notebook's best_model.joblib
  models/metrics.json        real evaluation results consumed by the GUI

Usage:  python train_model.py [--data path/to/diabetic_retinopathy.xlsx]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.config import (CLASS_LABELS, FINAL_MODEL, METRICS_PATH, MODEL_PATH,
                        MODELS_DIR, RANDOM_STATE)
from src.data import DataError, find_dataset_path, load_dataset, split_dataset


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--data", type=Path, default=None, help="dataset path (default: data/diabetic_retinopathy.xlsx)")
    args = ap.parse_args()

    path = args.data or find_dataset_path()
    if path is None or not Path(path).exists():
        print("ERROR: dataset not found.\n"
              "Place 'diabetic_retinopathy.xlsx' in the data/ folder (or pass --data PATH), then run again.")
        return 1
    try:
        df, raw_rows = load_dataset(Path(path))
    except DataError as exc:
        print(f"ERROR: {exc}")
        return 1

    # ---- notebook cell 1 ----
    print(f"Dataset: {df.shape}  (raw rows: {raw_rows})")
    print(df["Class"].value_counts().to_string())
    print("Missing:", int(df.isna().sum().sum()))

    # ---- notebook cell 2 ----
    X_train, X_val, X_test, y_train, y_val, y_test = split_dataset(df)
    X = df.drop(columns="Class")
    print("Split:", len(X_train), len(X_val), len(X_test))

    # ---- notebook cell 4: tuning grid (train vs validation accuracy) ----
    configs = {
        "Logistic Regression": [
            (f"C={c}", make_pipeline(StandardScaler(),
                                     LogisticRegression(C=c, max_iter=5000, random_state=RANDOM_STATE)))
            for c in [0.001, 0.1, 1, 100]],
        "KNN": [
            (f"k={k}", make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k)))
            for k in [1, 5, 15, 50]],
        "Decision Tree (ID3)": [
            (f"max_depth={d}", DecisionTreeClassifier(criterion="entropy", max_depth=d,
                                                      random_state=RANDOM_STATE))
            for d in [2, 4, 8, None]],
    }
    rows = []
    for name, lst in configs.items():
        for setting, model in lst:
            model.fit(X_train, y_train)
            tr = accuracy_score(y_train, model.predict(X_train))
            va = accuracy_score(y_val, model.predict(X_val))
            gap = tr - va
            if tr < 0.70 and va < 0.70:
                diag = "Underfit"
            elif gap > 0.10:
                diag = "Overfit"
            else:
                diag = "Good fit"
            rows.append(dict(Model=name, Setting=setting, Train_Acc=round(tr, 4),
                             Val_Acc=round(va, 4), Gap=round(gap, 4), Diagnosis=diag))
    tuning = pd.DataFrame(rows)
    print("\nTuning:\n", tuning.to_string(index=False))

    # ---- notebook cell 5: final models ----
    final_models = {
        "Logistic Regression": make_pipeline(
            StandardScaler(), LogisticRegression(C=100, max_iter=5000, random_state=RANDOM_STATE)),
        "KNN": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=50)),
        "Decision Tree (ID3)": DecisionTreeClassifier(
            criterion="entropy", max_depth=4, random_state=RANDOM_STATE),
    }
    for name, model in final_models.items():
        model.fit(X_train, y_train)

    # ---- notebook cell 7: test-set evaluation ----
    comparison, cms = {}, {}
    for name, model in final_models.items():
        pred = model.predict(X_test)
        cms[name] = confusion_matrix(y_test, pred).tolist()
        comparison[name] = dict(
            Accuracy=float(accuracy_score(y_test, pred)),
            Precision=float(precision_score(y_test, pred)),
            Recall=float(recall_score(y_test, pred)),
            F1=float(f1_score(y_test, pred)))
    print("\nTest-set comparison:\n", pd.DataFrame(comparison).T.round(4).to_string())

    # ---- notebook cell 10: save the final model (same layout as the notebook) ----
    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump(dict(
        model=final_models[FINAL_MODEL],
        features=list(X.columns),
        model_name=FINAL_MODEL,
        classes=CLASS_LABELS,
        feature_stats=X.describe().loc[["min", "mean", "max"]].to_dict(),
    ), MODEL_PATH)

    metrics = dict(
        generated_at=datetime.now().isoformat(timespec="seconds"),
        random_state=RANDOM_STATE,
        final_model=FINAL_MODEL,
        dataset=dict(
            source_file=Path(path).name,
            raw_rows=int(raw_rows), rows=int(len(df)),
            duplicates_removed=int(raw_rows - len(df)),
            n_features=int(X.shape[1]), features=list(X.columns),
            class_counts={str(k): int(v) for k, v in df["Class"].value_counts().sort_index().items()}),
        split=dict(train=len(X_train), validation=len(X_val), test=len(X_test)),
        final_settings={"Logistic Regression": "C=100", "KNN": "k=50", "Decision Tree (ID3)": "max_depth=4"},
        tuning=tuning.to_dict(orient="records"),
        comparison=comparison,
        confusion_matrices=cms,
    )
    METRICS_PATH.write_text(json.dumps(metrics, indent=2))
    print(f"\nSaved -> {MODEL_PATH}\nSaved -> {METRICS_PATH}\nFinal model: {FINAL_MODEL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
