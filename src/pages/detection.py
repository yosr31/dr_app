import time

import pandas as pd
import streamlit as st

from .. import charts, history, model as model_mod, preprocessing as prep, services, theme, ui
from ..config import CLASS_LABELS, DISCLAIMER


def _run(art, X: pd.DataFrame, truth, source: str):
    with st.spinner("Running Logistic Regression…"):
        time.sleep(0.4)  # brief pause so the loading state is visible; inference itself is instant
        res = model_mod.predict_frame(art, X).reset_index(drop=True)
    res["true"] = list(truth) if truth is not None else None
    X = X.reset_index(drop=True)
    st.session_state["result"] = dict(source=source, X=X, res=res)
    history.append([dict(source=source, prediction=int(r.prediction), p_dr=float(r.p_dr), p_no_dr=float(r.p_no_dr),
                         true_label=None if pd.isna(r.true) else int(r.true)) for r in res.itertuples()])
    st.toast(f"Prediction complete · {len(res)} record{'s' if len(res) != 1 else ''}", icon=":material/check_circle:")


def _image_card():
    with ui.card("image"):
        ui.card_title("Fundus image", "Optional. Upload a retinal photo to preview and check its quality.", step=1)
        ui.html_block(ui.callout("<b>Visual reference only.</b> The model does not read this image. Predictions come from the extracted numeric "
                                 "features in step 2.", "info"))
        st.write("")
        up = st.file_uploader("Upload a fundus image", type=prep.ALLOWED_EXT, key="fundus", label_visibility="collapsed",
                              help=f"PNG, JPG, TIFF or BMP, up to {prep.MAX_IMAGE_MB} MB. Colour fundus photographs work best.")
        if up is None:
            st.session_state.pop("img_report", None)
            ui.html_block('<div class="card-sub" style="margin-top:.6rem">Tip: a centred, in-focus colour photograph of the retina, at least 512 px on the short side.</div>')
            return
        if st.session_state.get("img_id") != up.file_id:
            with st.spinner("Validating and preprocessing image…"):
                st.session_state["img_report"] = prep.validate_image(up)
            st.session_state["img_id"] = up.file_id
            if not st.session_state["img_report"].ok:
                st.toast("Image rejected. See the checks below.", icon=":material/error:")
        rep = st.session_state["img_report"]
        c1, c2 = st.columns([1.15, 1], gap="medium")
        with c1:
            if rep.ok:
                view = st.radio("View", ["Original", "Enhanced (green channel)"], horizontal=True, label_visibility="collapsed", key="img_view")
                st.image(rep.original if view == "Original" else rep.enhanced, use_container_width=True)
            else:
                ui.html_block(ui.empty_state("Can't preview this file", "Upload a different image to continue.", "image", True))
        with c2:
            kind = {"pass": ("good", "Ready"), "warn": ("warn", "Usable, with notes"), "fail": ("bad", "Rejected")}[rep.overall]
            ui.html_block(f'<div style="margin-bottom:.4rem">{ui.badge(kind[1], kind[0], "check-circle" if rep.overall == "pass" else "alert")}</div>')
            ui.html_block("".join(f'<div class="check"><span class="ck {c.status}">{ui.icon("x" if c.status == "fail" else ("alert" if c.status == "warn" else "check"), 13, 2.6)}</span>'
                                  f'<div class="ct"><div class="cn">{c.name}</div><div class="cd">{c.detail}</div></div></div>' for c in rep.checks))
            if rep.ok:
                ui.html_block('<div class="card-sub" style="margin-top:.6rem">Preprocessing: EXIF orientation fix, RGB conversion, resize for display, green-channel contrast stretch.</div>')


def _features_card(art):
    feats, stats = art["features"], art["feature_stats"]
    with ui.card("features"):
        ui.card_title("Retinal features", f"The model uses {len(feats)} numeric features extracted from the fundus image.", step=2)
        tab_manual, tab_csv, tab_sample = st.tabs(["Manual entry", "CSV upload", "Dataset sample"])

        # ------------------------------------------------ manual
        with tab_manual:
            def _reset():
                for f in feats:
                    st.session_state[f"feat_{f}"] = float(stats[f]["mean"])
            with st.form("manual_form", border=False):
                cols = st.columns(3)
                vals = {}
                for i, f in enumerate(feats):
                    lo, hi, mean = float(stats[f]["min"]), float(stats[f]["max"]), float(stats[f]["mean"])
                    step = (hi - lo) / 100 if hi > lo else 0.01
                    vals[f] = cols[i % 3].number_input(f, min_value=lo, max_value=hi, value=st.session_state.get(f"feat_{f}", mean),
                                                       step=float(step), format="%.4f", key=f"feat_{f}", help=f"Training range: {lo:.4g} to {hi:.4g}")
                submitted = st.form_submit_button("Run prediction", type="primary", use_container_width=True, icon=":material/play_arrow:")
            st.button("Reset to dataset averages", on_click=_reset, icon=":material/restart_alt:", key="reset_feats")
            if submitted:
                _run(art, pd.DataFrame([vals]), None, "Manual entry")

        # ------------------------------------------------ csv
        with tab_csv:
            ui.html_block(ui.callout(f"Upload a CSV or Excel file with a header row containing the {len(feats)} feature columns. "
                                     "An optional <code>Class</code> column is used to compare predictions with known labels.", "info"))
            tmpl = pd.DataFrame([{f: stats[f]["mean"] for f in feats}])
            st.download_button("Download template", tmpl.to_csv(index=False).encode(), "feature_template.csv", "text/csv",
                               icon=":material/download:", key="dl_tmpl")
            up = st.file_uploader("Features file", type=["csv", "xlsx", "xls"], key="csv_up", label_visibility="collapsed")
            if up is not None:
                rep = prep.validate_feature_csv(up, feats, stats)
                for e in rep.errors:
                    ui.html_block(ui.callout(e, "bad"))
                for w in rep.warnings:
                    ui.html_block(ui.callout(w, "warn"))
                if rep.ok:
                    ui.html_block(ui.callout(f"<b>{len(rep.features):,} valid row(s)</b> ready for prediction.", "good"))
                    prev = rep.features.head(5).round(4)
                    ui.html_block(ui.html_table(prev.iloc[:, :6].assign(**{"…": "…"}) if prev.shape[1] > 6 else prev, formats={c: (lambda v: f"{v:.4g}") for c in prev.columns}))
                    if st.button(f"Run prediction on {len(rep.features):,} row(s)", type="primary", use_container_width=True, key="run_csv", icon=":material/play_arrow:"):
                        _run(art, rep.features, rep.truth, "CSV upload")
                elif not rep.errors:
                    pass
            else:
                ui.html_block('<div class="card-sub" style="margin-top:.6rem">No file selected yet.</div>')

        # ------------------------------------------------ dataset sample
        with tab_sample:
            split = services.get_test_split()
            if split is None:
                ui.html_block(ui.empty_state("Dataset not available", "Place <code>diabetic_retinopathy.xlsx</code> in the <code>data/</code> folder to pick real records from the held-out test set.", "database", True))
            else:
                X_test, y_test = split
                ui.html_block(ui.callout("These records come from the <b>held-out test set</b>, so the model has never trained on them.", "info"))
                idx = list(X_test.index)
                if "sample_idx" not in st.session_state or st.session_state["sample_idx"] not in idx:
                    st.session_state["sample_idx"] = idx[0]
                c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
                c1.selectbox("Test record", idx, key="sample_idx", format_func=lambda i: f"Record #{i}")
                if c2.button("Random", icon=":material/shuffle:", use_container_width=True, key="rand_sample"):
                    st.session_state["sample_idx"] = int(pd.Series(idx).sample(1).iloc[0])
                    st.rerun()
                i = st.session_state["sample_idx"]
                with st.expander("View feature values"):
                    row = X_test.loc[i]
                    ui.html_block(ui.html_table(pd.DataFrame({"Feature": row.index, "Value": row.values}), formats={"Value": lambda v: f"{v:.4f}"}))
                if st.button("Run prediction", type="primary", use_container_width=True, key="run_sample", icon=":material/play_arrow:"):
                    _run(art, X_test.loc[[i]], [int(y_test.loc[i])], f"Dataset sample #{i}")


def _result_panel(art):
    p = theme.palette()
    r = st.session_state.get("result")
    with ui.card("result"):
        ui.card_title("Result", "Logistic Regression prediction", "target")
        if r is None:
            ui.html_block(ui.empty_state("No prediction yet", "Provide features in step 2 (type them in, upload a CSV, or pick a dataset record) and run the prediction.", "activity"))
            return
        res, X = r["res"], r["X"]
        i = 0
        if len(res) > 1:
            n_pos = int((res["prediction"] == 1).sum())
            ui.html_block(ui.badge(f"{len(res)} rows", "muted") + " " + ui.badge(f"{n_pos} DR detected", "bad") + " " + ui.badge(f"{len(res) - n_pos} No DR", "good"))
            out = X.copy()
            out.insert(0, "Prediction", res["prediction"].map(CLASS_LABELS))
            out.insert(1, "P(DR)", res["p_dr"].round(4))
            st.download_button("Download results (CSV)", out.to_csv(index=False).encode(), "predictions.csv", "text/csv", icon=":material/download:", key="dl_res")
            i = st.selectbox("Inspect row", list(range(len(res))), format_func=lambda k: f"Row {k + 1}: {'DR' if res.loc[k, 'prediction'] == 1 else 'No DR'} ({res.loc[k, 'p_dr']:.0%})", key="inspect_row")
        row = res.loc[i]
        pos = int(row["prediction"]) == 1
        conf = max(row["p_dr"], row["p_no_dr"])
        ui.html_block(f'<div class="verdict {"pos" if pos else "neg"}"><div class="vi">{ui.icon("alert" if pos else "check", 24, 2.4)}</div>'
                      f'<div><div class="vt">{CLASS_LABELS[int(row["prediction"])]}</div><div class="vs">Confidence {conf:.1%} · {r["source"]}</div></div></div>')
        st.plotly_chart(charts.probability_gauge(float(row["p_dr"]), p), use_container_width=True, config={"displayModeBar": False}, theme=None)
        ui.html_block(f'<div class="probrow"><div class="pl"><span>No diabetic retinopathy</span><b>{row["p_no_dr"]:.1%}</b></div><div class="probbar"><span style="width:{row["p_no_dr"] * 100:.1f}%;background:var(--good)"></span></div></div>'
                      f'<div class="probrow"><div class="pl"><span>Diabetic retinopathy</span><b>{row["p_dr"]:.1%}</b></div><div class="probbar"><span style="width:{row["p_dr"] * 100:.1f}%;background:var(--bad)"></span></div></div>')
        if pd.notna(row.get("true")):
            match = int(row["true"]) == int(row["prediction"])
            st.write("")
            ui.html_block(ui.callout(f"Label in the dataset: <b>{CLASS_LABELS[int(row['true'])]}</b>. The prediction {'<b>matches</b>' if match else '<b>does not match</b>'}.", "good" if match else "warn"))
        st.write("")
        ui.html_block('<div class="card-title" style="font-size:.92rem">What drove this result</div><div class="card-sub">Largest feature contributions to the log-odds (coefficient × standardised value).</div>')
        st.plotly_chart(charts.contributions_bar(model_mod.contributions(art, X.loc[[i]]), p), use_container_width=True, config={"displayModeBar": False}, theme=None)


def render():
    art, err = services.get_artifact()
    if art is None:
        if err and "not found" not in err.lower():
            ui.html_block(ui.callout(f"<b>Model problem.</b> {err}", "bad"))
            st.write("")
        ui.setup_required(not services.status()["dataset"], True)
        return

    left, right = st.columns([1.2, 1], gap="large")
    with left:
        _image_card()
        st.write("")
        _features_card(art)
    with right:
        _result_panel(art)
    st.write("")
    ui.html_block(ui.callout(f"<b>Not a medical diagnosis.</b> {DISCLAIMER}", "warn", "shield"))
