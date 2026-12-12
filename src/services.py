"""Cached accessors: the model and dataset load once, not on every rerun."""
from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from . import data as data_mod
from . import model as model_mod
from .config import METRICS_PATH, MODEL_PATH


def _mtime(path) -> float:
    return path.stat().st_mtime if path and path.exists() else 0.0


@st.cache_resource(show_spinner=False)
def _artifact(mtime: float):
    return model_mod.load_artifact(MODEL_PATH)


def get_artifact() -> tuple[dict | None, str | None]:
    if not MODEL_PATH.exists():
        return None, "Model file not found."
    try:
        return _artifact(_mtime(MODEL_PATH)), None
    except model_mod.ModelError as exc:
        return None, str(exc)


@st.cache_data(show_spinner=False)
def _metrics(mtime: float) -> dict:
    return json.loads(METRICS_PATH.read_text())


def get_metrics() -> dict | None:
    if not METRICS_PATH.exists():
        return None
    try:
        return _metrics(_mtime(METRICS_PATH))
    except (ValueError, OSError):
        return None


@st.cache_data(show_spinner=False)
def _dataset(path_str: str, mtime: float):
    from pathlib import Path
    return data_mod.load_dataset(Path(path_str))


def get_dataset() -> tuple[pd.DataFrame | None, int | None, str | None]:
    path = data_mod.find_dataset_path()
    if path is None:
        return None, None, "Dataset not found."
    try:
        df, raw = _dataset(str(path), _mtime(path))
        return df, raw, None
    except data_mod.DataError as exc:
        return None, None, str(exc)


@st.cache_data(show_spinner=False)
def _splits(path_str: str, mtime: float):
    df, _ = _dataset(path_str, mtime)
    return data_mod.split_dataset(df)


def get_test_split():
    """Held-out test rows (same split as the notebook) for the 'dataset sample' input mode."""
    path = data_mod.find_dataset_path()
    if path is None:
        return None
    try:
        _, _, X_test, _, _, y_test = _splits(str(path), _mtime(path))
        return X_test, y_test
    except Exception:  # noqa: BLE001
        return None


def status() -> dict:
    art, merr = get_artifact()
    return dict(model=art is not None, model_error=merr if MODEL_PATH.exists() else None,
                metrics=get_metrics() is not None, dataset=data_mod.find_dataset_path() is not None)
