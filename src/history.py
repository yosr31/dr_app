"""Local prediction log (CSV) used by the dashboard."""
from __future__ import annotations

from datetime import datetime

import pandas as pd

from .config import HISTORY_PATH

COLUMNS = ["timestamp", "source", "prediction", "p_dr", "p_no_dr", "true_label"]


def append(records: list[dict]) -> None:
    if not records:
        return
    now = datetime.now().isoformat(timespec="seconds")
    df = pd.DataFrame([{**{c: None for c in COLUMNS}, "timestamp": now, **r} for r in records])[COLUMNS]
    HISTORY_PATH.parent.mkdir(exist_ok=True)
    df.to_csv(HISTORY_PATH, mode="a", header=not HISTORY_PATH.exists(), index=False)


def load() -> pd.DataFrame:
    if not HISTORY_PATH.exists():
        return pd.DataFrame(columns=COLUMNS)
    try:
        df = pd.read_csv(HISTORY_PATH)
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        return df.dropna(subset=["timestamp"]).reset_index(drop=True)
    except Exception:  # noqa: BLE001 - corrupted log should never break the app
        return pd.DataFrame(columns=COLUMNS)


def clear() -> None:
    if HISTORY_PATH.exists():
        HISTORY_PATH.unlink()
