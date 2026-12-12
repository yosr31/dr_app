import pandas as pd
import streamlit as st

from .. import charts, services, theme, ui
from ..config import FINAL_MODEL, MODEL_ORDER

METRICS = ["Accuracy", "Precision", "Recall", "F1"]


def render():
    p = theme.palette()
    m = services.get_metrics()
    if m is None:
        ui.html_block(ui.empty_state("No evaluation results yet", "Run <code>python train_model.py</code> once. It evaluates all three models on the held-out test set and saves the real results here.", "chart"))
        return

    comp = pd.DataFrame(m["comparison"]).T.reindex([x for x in MODEL_ORDER if x in m["comparison"]])[METRICS]
    comp.index.name = "Model"
    sp, cms = m["split"], m["confusion_matrices"]
    lr = comp.loc[FINAL_MODEL]

    # Why LR: computed from the real numbers, never asserted
    ranks = {k: int(comp[k].rank(ascending=False, method="min")[FINAL_MODEL]) for k in METRICS}
    firsts = [k for k, v in ranks.items() if v == 1]
    why = (f"ranks first on {', '.join(firsts)}" if firsts else "does not rank first on any single metric")
    ui.html_block(f'<div class="hero"><div style="display:flex;gap:.5rem;flex-wrap:wrap;margin-bottom:.6rem">{ui.badge("Final selected model", "accent", "award")}'
                  f'{ui.badge(m["final_settings"][FINAL_MODEL], "muted")}</div><h2>{FINAL_MODEL}</h2>'
                  f'<p>On the {sp["test"]}-record test set it {why}. All numbers below come from the evaluation run in <code>train_model.py</code> (same split and settings as the notebook).</p></div>')
    st.write("")
    cols = st.columns(4)
    for c, k, ic in zip(cols, METRICS, ["target", "shield", "eye", "trend"]):
        c.markdown(ui.kpi(k if k != "F1" else "F1-score", f"{lr[k] * 100:.1f}%", f"Rank {ranks[k]} of {len(comp)}", ic, "var(--accent)", lr[k]), unsafe_allow_html=True)
    st.write("")

    t1, t2, t3 = st.tabs(["Model comparison", "Confusion matrices", "Hyper-parameter check"])
    with t1:
        left, right = st.columns([1.5, 1], gap="medium")
        with left, ui.card("cmp"):
            ui.card_title("Test-set metrics", "Higher is better. Every model is scored on the same held-out records.", "chart")
            st.plotly_chart(charts.model_comparison(comp, p), use_container_width=True, config={"displayModeBar": False}, theme=None)
        with right, ui.card("radar"):
            ui.card_title("Profile", "Shape of each model across the four metrics", "layers")
            st.plotly_chart(charts.radar(comp, p), use_container_width=True, config={"displayModeBar": False}, theme=None)
        st.write("")
        with ui.card("tbl"):
            ui.card_title("Results table", f"Final settings and test-set scores. Test set: {sp['test']} records.", "list")
            t = comp.reset_index().rename(columns={"Model": "Model"})
            t.insert(1, "Setting", t["Model"].map(m["final_settings"]))
            t["Model"] = t["Model"].map(lambda x: f"{x}  " + ui.badge("Selected", "accent") if x == FINAL_MODEL else x)
            hl = next((v for v in t["Model"] if FINAL_MODEL in v), None)
            ui.html_block(ui.html_table(t, highlight=hl, key_col="Model",
                                        formats={k: (lambda v: f"{v:.4f}") for k in METRICS}))
    with t2:
        cols = st.columns(len(comp), gap="medium")
        for col, name in zip(cols, comp.index):
            cm = cms[name]
            with col, ui.card(f"cm-{name}"):
                sel = ui.badge("Selected", "accent", "award") if name == FINAL_MODEL else ""
                ui.html_block(f'<div class="card-title">{name} {sel}</div><div class="card-sub">{m["final_settings"][name]}</div>')
                st.plotly_chart(charts.confusion_matrix(cm, p, name), use_container_width=True, config={"displayModeBar": False}, theme=None)
                ui.html_block(f'<div style="display:flex;gap:.4rem;flex-wrap:wrap">{ui.badge(f"TN {cm[0][0]}", "good")}{ui.badge(f"FP {cm[0][1]}", "warn")}{ui.badge(f"FN {cm[1][0]}", "bad")}{ui.badge(f"TP {cm[1][1]}", "good")}</div>')
        st.write("")
        ui.html_block(ui.callout("<b>Reading the matrix:</b> rows are the actual class, columns the predicted class. A <b>false negative (FN)</b> is a DR case the model missed, which matters most in screening. A <b>false positive (FP)</b> is a healthy eye flagged for review.", "info"))
    with t3:
        with ui.card("tune"):
            ui.card_title("Train vs. validation accuracy", "Settings compared on the validation split before choosing the final configuration.", "activity")
            tune = pd.DataFrame(m["tuning"])
            st.plotly_chart(charts.tuning_chart(tune, p), use_container_width=True, config={"displayModeBar": False}, theme=None)
            tbl = tune.copy()
            tbl["Diagnosis"] = tbl["Diagnosis"].map({"Good fit": ui.badge("Good fit", "good"), "Overfit": ui.badge("Overfit", "bad"), "Underfit": ui.badge("Underfit", "warn")})
            ui.html_block(ui.html_table(tbl, formats={c: (lambda v: f"{v:.4f}") for c in ["Train_Acc", "Val_Acc", "Gap"]}))
