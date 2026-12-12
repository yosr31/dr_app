"""Validation helpers for uploaded fundus images and feature CSV files."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_IMAGE_MB = 25
MIN_SIDE = 200
PREVIEW_MAX = 900
ALLOWED_EXT = ["png", "jpg", "jpeg", "tif", "tiff", "bmp"]


@dataclass
class Check:
    name: str
    status: str  # pass | warn | fail
    detail: str


@dataclass
class ImageReport:
    ok: bool
    checks: list[Check] = field(default_factory=list)
    original: Image.Image | None = None
    enhanced: Image.Image | None = None
    size: tuple[int, int] | None = None

    @property
    def overall(self) -> str:
        if any(c.status == "fail" for c in self.checks):
            return "fail"
        return "warn" if any(c.status == "warn" for c in self.checks) else "pass"


def _laplacian_var(gray: np.ndarray) -> float:
    g = gray.astype(np.float32)
    lap = -4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    return float(lap.var())


def validate_image(file) -> ImageReport:
    """Validate an uploaded image (Streamlit UploadedFile or file-like) and build previews."""
    checks: list[Check] = []
    size_mb = getattr(file, "size", 0) / 1e6
    if size_mb > MAX_IMAGE_MB:
        checks.append(Check("File size", "fail", f"{size_mb:.1f} MB exceeds the {MAX_IMAGE_MB} MB limit"))
        return ImageReport(False, checks)
    checks.append(Check("File size", "pass", f"{size_mb:.2f} MB"))

    try:
        file.seek(0)
        img = Image.open(file)
        img.load()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        checks.append(Check("Readable image", "fail", "The file could not be opened as an image"))
        return ImageReport(False, checks)
    checks.append(Check("Readable image", "pass", f"{img.format or 'Image'} format"))

    w, h = img.size
    if min(w, h) < MIN_SIDE:
        checks.append(Check("Resolution", "fail", f"{w}×{h}px is below the {MIN_SIDE}px minimum side"))
        return ImageReport(False, checks, img, None, (w, h))
    checks.append(Check("Resolution", "pass" if min(w, h) >= 512 else "warn",
                        f"{w}×{h}px" + ("" if min(w, h) >= 512 else " (low; 512px+ recommended)")))

    rgb = ImageOps.exif_transpose(img).convert("RGB")
    rgb.thumbnail((PREVIEW_MAX, PREVIEW_MAX))
    arr = np.asarray(rgb).astype(np.float32)
    gray = arr.mean(axis=2)

    mean_b = float(gray.mean())
    if mean_b < 25:
        checks.append(Check("Brightness", "warn", f"Very dark (mean {mean_b:.0f}/255)"))
    elif mean_b > 200:
        checks.append(Check("Brightness", "warn", f"Overexposed (mean {mean_b:.0f}/255)"))
    else:
        checks.append(Check("Brightness", "pass", f"Mean {mean_b:.0f}/255"))

    sharp = _laplacian_var(gray)
    checks.append(Check("Sharpness", "pass" if sharp >= 8 else "warn",
                        "Focus looks adequate" if sharp >= 8 else "Image may be blurry"))

    hh, ww = gray.shape
    ph, pw = max(1, hh // 10), max(1, ww // 10)
    corners = np.mean([gray[:ph, :pw].mean(), gray[:ph, -pw:].mean(),
                       gray[-ph:, :pw].mean(), gray[-ph:, -pw:].mean()])
    center = gray[hh // 3: 2 * hh // 3, ww // 3: 2 * ww // 3].mean()
    fundus_like = center > 20 and corners < 0.6 * center
    checks.append(Check("Fundus layout", "pass" if fundus_like else "warn",
                        "Circular field with dark surround detected" if fundus_like
                        else "Does not look like a typical fundus photograph"))

    # Contrast-enhanced green channel: the channel clinicians usually inspect for lesions.
    green = Image.fromarray(arr[:, :, 1].astype(np.uint8))
    enhanced = ImageOps.autocontrast(green, cutoff=1).convert("RGB")
    return ImageReport(True, checks, rgb, enhanced, (w, h))


# --------------------------------------------------------------------------- CSV
@dataclass
class CsvReport:
    ok: bool
    features: pd.DataFrame | None = None
    truth: pd.Series | None = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def validate_feature_csv(file, features: list[str], stats: dict) -> CsvReport:
    """Validate an uploaded CSV/XLSX of extracted features."""
    name = getattr(file, "name", "").lower()
    try:
        file.seek(0)
        df = pd.read_excel(file) if name.endswith((".xlsx", ".xls")) else pd.read_csv(file)
    except Exception:  # noqa: BLE001
        return CsvReport(False, errors=["The file could not be read as CSV or Excel."])
    if df.empty:
        return CsvReport(False, errors=["The file has no rows."])

    df.columns = [str(c).strip() for c in df.columns]
    warnings: list[str] = []
    missing = [f for f in features if f not in df.columns]
    truth = None
    if "Class" in df.columns:
        t = df["Class"].astype(str).str.extract(r"(\d)")[0]
        truth = pd.to_numeric(t, errors="coerce")

    if missing:
        numeric = df.drop(columns=[c for c in ["Class"] if c in df.columns]).select_dtypes("number")
        if not set(features) & set(df.columns) and numeric.shape[1] == len(features):
            numeric.columns = features
            df = numeric
            warnings.append("Column names did not match, so columns were mapped to the features by position.")
        else:
            shown = ", ".join(missing[:5]) + (f" … (+{len(missing) - 5} more)" if len(missing) > 5 else "")
            return CsvReport(False, errors=[f"Missing {len(missing)} required column(s): {shown}"])

    X = df[features].apply(pd.to_numeric, errors="coerce")
    bad = X.isna().any(axis=1)
    if bad.all():
        return CsvReport(False, errors=["No row has complete numeric values for all features."])
    if bad.any():
        warnings.append(f"{int(bad.sum())} row(s) with missing or non-numeric values were skipped.")
    keep = ~bad
    X = X[keep].reset_index(drop=True)
    if truth is not None:
        truth = truth[keep.values].reset_index(drop=True)

    lo = pd.Series({f: stats[f]["min"] for f in features})
    hi = pd.Series({f: stats[f]["max"] for f in features})
    out = ((X < lo) | (X > hi)).any(axis=1).sum()
    if out:
        warnings.append(f"{int(out)} row(s) have values outside the training range; predictions may be less reliable.")
    if len(X) > 5000:
        X = X.head(5000)
        warnings.append("Only the first 5,000 rows are used.")
        truth = truth.head(5000) if truth is not None else None
    return CsvReport(True, X, truth, [], warnings)
