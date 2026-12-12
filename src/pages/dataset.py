import pandas as pd
import streamlit as st

from .. import charts, services, theme, ui
from ..config import CLASS_LABELS, SAMPLE_IMAGES_DIR, TARGET


def render():
    p = theme.palette()
    df, raw_rows, err = services.get_dataset()
    m = services.get_metrics()
    if df is None:
        ui.html_block(ui.empty_state("Dataset not found" if "not found" in (err or "").lower() else "Dataset problem",
                                     (err or "") + " Copy <code>diabetic_retinopathy.xlsx</code> into the <code>data/</code> folder and refresh.", "database"))
        if m:
            st.write("")
            ui.html_block(ui.callout(f"Saved summary from training: {m['dataset']['rows']:,} records, {m['dataset']['n_features']} features, "
                                     f"{m['dataset']['class_counts'].get('0', 0)} No DR and {m['dataset']['class_counts'].get('1', 0)} DR.", "info"))
        return

    X = df.drop(columns=TARGET)
    counts = df[TARGET].value_counts().to_dict()
    cols = st.columns(4)
    cols[0].markdown(ui.kpi("Records", f"{len(df):,}", f"{raw_rows - len(df)} duplicate(s) removed from {raw_rows:,}", "database", "var(--accent)"), unsafe_allow_html=True)
    cols[1].markdown(ui.kpi("Features", f"{X.shape[1]}", "Numeric, extracted from images", "layers", "var(--accent2)"), unsafe_allow_html=True)
    cols[2].markdown(ui.kpi("No DR (0)", f"{counts.get(0, 0):,}", f"{counts.get(0, 0) / len(df):.1%} of records", "check-circle", "var(--good)", counts.get(0, 0) / len(df)), unsafe_allow_html=True)
    cols[3].markdown(ui.kpi("DR (1)", f"{counts.get(1, 0):,}", f"{counts.get(1, 0) / len(df):.1%} of records", "alert", "var(--bad)", counts.get(1, 0) / len(df)), unsafe_allow_html=True)
    st.write("")

    t1, t2, t3, t4 = st.tabs(["Overview", "Distributions", "Correlations", "Sample records"])
    with t1:
        left, right = st.columns([1, 1.5], gap="medium")
        with left, ui.card("cls"):
            ui.card_title("Class distribution", "Share of each class after cleaning", "layers")
            st.plotly_chart(charts.class_distribution(counts, p), use_container_width=True, config={"displayModeBar": False}, theme=None)
            if m:
                sp = m["split"]
                ui.html_block(f'<div class="card-sub">Stratified split (random_state=42): {ui.badge(f"Train {sp['train']}", "muted")} {ui.badge(f"Validation {sp['validation']}", "muted")} {ui.badge(f"Test {sp['test']}", "muted")}</div>')
        with right, ui.card("stats"):
            ui.card_title("Feature statistics", "Count, mean, spread and range for every feature", "list")
            d = X.describe().T[["mean", "std", "min", "50%", "max"]].rename(columns={"50%": "median"}).reset_index().rename(columns={"index": "Feature"})
            ui.html_block('<div style="max-height:380px;overflow:auto;border-radius:14px">' + ui.html_table(d, formats={c: (lambda v: f"{v:.4g}") for c in ["mean", "std", "min", "median", "max"]}) + '</div>')
    with t2:
        feat = st.selectbox("Feature", list(X.columns), key="ds_feature")
        left, right = st.columns(2, gap="medium")
        with left, ui.card("hist"):
            ui.card_title("Histogram by class", "Overlap shows how separable the classes are on this feature", "chart")
            st.plotly_chart(charts.feature_hist(df, feat, TARGET, p), use_container_width=True, config={"displayModeBar": False}, theme=None)
        with right, ui.card("box"):
            ui.card_title("Box plot by class", "Median, quartiles and mean (dashed)", "chart")
            st.plotly_chart(charts.feature_box(df, feat, TARGET, p), use_container_width=True, config={"displayModeBar": False}, theme=None)
    with t3:
        left, right = st.columns([1.5, 1], gap="medium")
        with left, ui.card("corr"):
            ui.card_title("Feature correlation", "Pearson correlation between features", "layers")
            st.plotly_chart(charts.corr_heatmap(X.corr(), p), use_container_width=True, config={"displayModeBar": False}, theme=None)
        with right, ui.card("tcorr"):
            ui.card_title("Relation to the class", "Correlation of each feature with DR (1)", "target")
            st.plotly_chart(charts.target_corr_bar(X.corrwith(df[TARGET]), p), use_container_width=True, config={"displayModeBar": False}, theme=None)
    with t4:
        ui.html_block(ui.callout("The dataset stores <b>numeric features</b> extracted from retinal images, not the images themselves. The cards below are real records from the file.", "info"))
        st.write("")
        c1, c2 = st.columns([1, 3], vertical_alignment="bottom")
        cls = c1.selectbox("Show", ["Any class", CLASS_LABELS[0], CLASS_LABELS[1]], key="ds_cls")
        if c2.button("Shuffle", icon=":material/shuffle:", key="ds_shuffle"):
            st.session_state["ds_seed"] = int(pd.Timestamp.now().timestamp())
        pool = df if cls == "Any class" else df[df[TARGET] == (0 if cls == CLASS_LABELS[0] else 1)]
        sample = pool.sample(min(6, len(pool)), random_state=st.session_state.get("ds_seed", 7))
        for row_cols in [sample.iloc[:3], sample.iloc[3:]]:
            if row_cols.empty:
                continue
            cs = st.columns(3, gap="medium")
            for c, (idx, r) in zip(cs, row_cols.iterrows()):
                pos = int(r[TARGET]) == 1
                lines = "".join(f'<div class="rr"><span>{f}</span><b>{r[f]:.4g}</b></div>' for f in list(X.columns)[:6])
                c.markdown(f'<div class="rec"><div class="rh"><span>Record #{idx}</span>{ui.badge("DR" if pos else "No DR", "bad" if pos else "good")}</div>{lines}'
                           f'<div class="rr" style="opacity:.7"><span>+ {X.shape[1] - 6} more features</span></div></div>', unsafe_allow_html=True)
            st.write("")
        st.write("")
        with ui.card("imgs"):
            ui.card_title("Image gallery", "Optional fundus photos you add to data/sample_images/", "image")
            imgs = sorted([f for ext in ("*.png", "*.jpg", "*.jpeg") for f in SAMPLE_IMAGES_DIR.glob(ext)]) if SAMPLE_IMAGES_DIR.exists() else []
            if imgs:
                gc = st.columns(4)
                for i, f in enumerate(imgs[:12]):
                    gc[i % 4].image(str(f), caption=f.name, use_container_width=True)
            else:
                ui.html_block(ui.empty_state("No images added", "The dataset has no pictures. To show a gallery here, put a few fundus photos (PNG or JPG) in <code>data/sample_images/</code>.", "image", True))
