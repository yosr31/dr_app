"""Model loading and inference for the saved Logistic Regression pipeline."""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

REQUIRED_KEYS = {"model", "features", "model_name", "classes", "feature_stats"}


class ModelError(Exception):
    pass


def load_artifact(path: Path) -> dict:
    if not Path(path).exists():
        raise ModelError("Model file not found.")
    try:
        art = joblib.load(path)
    except Exception as exc:  # noqa: BLE001
        raise ModelError(f"Could not load the model file: {exc}") from exc
    if not isinstance(art, dict) or not REQUIRED_KEYS.issubset(art):
        raise ModelError("The model file does not have the expected structure. Re-run train_model.py.")
    return art


def predict_frame(art: dict, X: pd.DataFrame) -> pd.DataFrame:
    """Predict for rows of X (columns must contain all expected features)."""
    model = art["model"]
    Xf = X[art["features"]].astype(float)
    pred = model.predict(Xf)
    out = pd.DataFrame(index=X.index)
    out["prediction"] = pred.astype(int)
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(Xf)
        classes = list(model.classes_)
        out["p_no_dr"] = proba[:, classes.index(0)]
        out["p_dr"] = proba[:, classes.index(1)]
    else:  # pragma: no cover - Logistic Regression always supports it
        out["p_no_dr"] = np.nan
        out["p_dr"] = np.nan
    return out


def contributions(art: dict, row: pd.DataFrame) -> pd.Series:
    """Per-feature contribution to the DR log-odds: coefficient x standardised value."""
    model = art["model"]
    scaler = model.named_steps["standardscaler"]
    clf = model.named_steps["logisticregression"]
    z = scaler.transform(row[art["features"]].astype(float))[0]
    return pd.Series(clf.coef_[0] * z, index=art["features"])
