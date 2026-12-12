"""Reusable UI building blocks (HTML snippets and small Streamlit helpers)."""
from __future__ import annotations

import html

import pandas as pd
import streamlit as st

_ICONS = {
    "eye": '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
    "dashboard": '<rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "check-circle": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "upload": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" x2="12" y1="3" y2="15"/>',
    "image": '<rect width="18" height="18" x="3" y="3" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/>',
    "layers": '<path d="m12 2 10 5-10 5L2 7l10-5Z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/>',
    "trend": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "minus": '<path d="M5 12h14"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M15 2v2M15 20v2M2 15h2M2 9h2M20 15h2M20 9h2M9 2v2M9 20v2"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    "moon": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
}


def icon(name: str, size: int = 18, stroke: float = 2) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{_ICONS[name]}</svg>')


def html_block(s: str) -> None:
    st.markdown(s, unsafe_allow_html=True)


def card(name: str):
    """A themed card container. The key is stable across reruns (so tabs and widgets inside keep their
    state) and must be unique on a page."""
    return st.container(key=f"card-{name}")


def card_title(title: str, subtitle: str = "", icon_name: str | None = None, step: int | None = None) -> None:
    lead = f'<span class="step">{step}</span>' if step else (icon(icon_name, 18) if icon_name else "")
    sub = f'<div class="card-sub">{subtitle}</div>' if subtitle else ""
    html_block(f'<div class="card-title">{lead}{html.escape(title)}</div>{sub}')


def kpi(label: str, value: str, sub: str = "", icon_name: str = "activity", color: str = "var(--accent)",
        bar: float | None = None) -> str:
    bar_html = (f'<div class="kpi-bar"><span style="width:{max(0, min(1, bar)) * 100:.0f}%;background:{color}"></span></div>'
                if bar is not None else "")
    return (f'<div class="kpi"><div class="kpi-top"><span class="kpi-label">{label}</span>'
            f'<span class="kpi-icon" style="background:color-mix(in srgb, {color} 16%, transparent);color:{color}">{icon(icon_name, 18)}</span></div>'
            f'<div class="kpi-value">{value}</div><div class="kpi-sub">{sub}</div>{bar_html}</div>')


def badge(text: str, kind: str = "accent", icon_name: str | None = None) -> str:
    ic = icon(icon_name, 12, 2.4) if icon_name else ""
    return f'<span class="badge {kind}">{ic}{html.escape(text)}</span>'


def callout(text: str, kind: str = "info", icon_name: str | None = None) -> str:
    ic = icon_name or {"info": "info", "good": "check-circle", "bad": "alert", "warn": "alert"}[kind]
    return f'<div class="callout {kind}"><span class="ci">{icon(ic, 18)}</span><div>{text}</div></div>'


def empty_state(title: str, body: str, icon_name: str = "info", small: bool = False) -> str:
    return (f'<div class="empty{" small" if small else ""}"><div class="ei">{icon(icon_name, 24)}</div>'
            f'<h4>{title}</h4><p>{body}</p></div>')


def html_table(df: pd.DataFrame, highlight: str | None = None, key_col: str | None = None,
               formats: dict | None = None, num_cols: list[str] | None = None) -> str:
    """Theme-aware table (Streamlit's canvas grid ignores CSS, so we render our own)."""
    formats = formats or {}
    num_cols = num_cols or [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    head = "".join(f'<th class="{"num" if c in num_cols else ""}">{html.escape(str(c))}</th>' for c in df.columns)
    rows = []
    for _, r in df.iterrows():
        cls = ' class="hl"' if highlight is not None and key_col and r[key_col] == highlight else ""
        cells = []
        for c in df.columns:
            v = r[c]
            if c in formats and pd.notna(v):
                v = formats[c](v)
            elif isinstance(v, float):
                v = f"{v:.4f}"
            cells.append(f'<td class="{"num" if c in num_cols else ""}">{v if isinstance(v, str) and v.startswith("<") else html.escape(str(v))}</td>')
        rows.append(f"<tr{cls}>{''.join(cells)}</tr>")
    return f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def setup_required(missing_dataset: bool, missing_model: bool) -> None:
    """Friendly 'first run' guidance shown when files are missing."""
    steps = []
    if missing_dataset:
        steps.append("Copy <code>diabetic_retinopathy.xlsx</code> into the <code>data/</code> folder.")
    if missing_model:
        steps.append("Run <code>python train_model.py</code> once. It trains Logistic Regression, KNN and the Decision Tree with your notebook's exact settings and writes <code>models/best_model.joblib</code> and <code>models/metrics.json</code>.")
    steps.append("Restart or refresh this page.")
    items = "".join(f"<li style='margin:.25rem 0'>{s}</li>" for s in steps)
    html_block('<div class="empty"><div class="ei">' + icon("database", 24) + '</div><h4>Setup needed</h4>'
               f'<div style="text-align:left;max-width:560px;margin:0 auto;color:var(--muted);font-size:.88rem"><ol style="padding-left:1.2rem;margin:.3rem 0 0">{items}</ol></div></div>')
