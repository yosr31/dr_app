"""Dataset loading and splitting. Mirrors the notebook exactly."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from .config import DATASET_CANDIDATES, RANDOM_STATE, TARGET


class DataError(Exception):
    """Raised when the dataset is missing or malformed."""


def find_dataset_path() -> Path | None:
    for p in DATASET_CANDIDATES:
        if p.exists():
            return p
    return None


def load_raw(path: Path) -> pd.DataFrame:
    try:
        if path.suffix.lower() == ".csv":
            return pd.read_csv(path)
        return pd.read_excel(path)
    except Exception as exc:  # noqa: BLE001
        raise DataError(f"Could not read {path.name}: {exc}") from exc


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Notebook cell 1: extract the digit from Class, then drop duplicates."""
    if TARGET not in df.columns:
        raise DataError(f"The dataset has no '{TARGET}' column.")
    df = df.copy()
    df[TARGET] = df[TARGET].astype(str).str.extract(r"(\d)")[0].astype(int)
    return df.drop_duplicates()


def load_dataset(path: Path | None = None) -> tuple[pd.DataFrame, int]:
    """Return (cleaned dataframe, raw row count)."""
    path = path or find_dataset_path()
    if path is None:
        raise DataError("Dataset not found in the data/ folder.")
    raw = load_raw(path)
    return clean(raw), len(raw)


def split_dataset(df: pd.DataFrame):
    """Notebook cell 2: stratified 70/15/15 split, random_state=42."""
    X = df.drop(columns=TARGET)
    y = df[TARGET]
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.30, stratify=y, random_state=RANDOM_STATE)
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.50, stratify=y_temp, random_state=RANDOM_STATE)
    return X_train, X_val, X_test, y_train, y_val, y_test
