import streamlit as st

from .. import charts, history, nav, services, theme, ui
from ..config import FINAL_MODEL


def _pct(v: float) -> str:
    return f"{v * 100:.1f}%"


def render():
    p = theme.palette()
    s = services.status()
    metrics = services.get_metrics()
    h = history.load()
    lr = metrics["comparison"][FINAL_MODEL] if metrics else None

    ds = metrics["dataset"] if metrics else None
    chips = ""
    if lr:
        chips = (ui.badge(f"{FINAL_MODEL} · selected", "accent", "award") + " " + ui.badge(f"Test accuracy {_pct(lr['Accuracy'])}", "good", "target") + " "
                 + ui.badge(f"{ds['rows']:,} records · {ds['n_features']} features", "muted", "database"))
    ui.html_block('<div class="hero"><h2>Welcome back</h2><p>Screen extracted retinal features for signs of diabetic retinopathy, review how the '
                  'models performed on held-out data, and track your analyses in one place.</p>'
                  f'<div style="margin-top:1rem;display:flex;gap:.5rem;flex-wrap:wrap">{chips}</div></div>')
    st.write("")
    b1, _ = st.columns([1.3, 4])
    if b1.button("Start new analysis", type="primary", icon=":material/arrow_forward:", use_container_width=True):
        st.switch_page(nav.PAGES["detection"])

    if not (s["model"] and s["metrics"]):
        st.write("")
        ui.setup_required(not s["dataset"], True)
        return

    st.write("")
    total, pos = len(h), int((h["prediction"] == 1).sum()) if len(h) else 0
    neg = total - pos
    cols = st.columns(4)
    cols[0].markdown(ui.kpi("Total predictions", f"{total:,}", "Logged on this device", "activity", "var(--accent)"), unsafe_allow_html=True)
    cols[1].markdown(ui.kpi("DR detected", f"{pos:,}", f"{pos / total:.0%} of predictions" if total else "No predictions yet", "alert", "var(--bad)", pos / total if total else 0), unsafe_allow_html=True)
    cols[2].markdown(ui.kpi("No DR", f"{neg:,}", f"{neg / total:.0%} of predictions" if total else "No predictions yet", "check-circle", "var(--good)", neg / total if total else 0), unsafe_allow_html=True)
    cols[3].markdown(ui.kpi("Model accuracy", _pct(lr["Accuracy"]), "Held-out test set", "target", "var(--accent2)", lr["Accuracy"]), unsafe_allow_html=True)

    st.write("")
    cols = st.columns(3)
    for col, (name, ic, colr) in zip(cols, [("Precision", "shield", "var(--accent)"), ("Recall", "eye", "var(--accent)"), ("F1", "trend", "var(--accent)")]):
        col.markdown(ui.kpi(f"{name}" if name != "F1" else "F1-score", _pct(lr[name]), f"{FINAL_MODEL}, test set", ic, colr, lr[name]), unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([2, 1], gap="medium")
    with left, ui.card("timeline"):
        ui.card_title("Prediction activity", "Predictions per day, by outcome", "activity")
        if total:
            st.plotly_chart(charts.predictions_timeline(h, p), use_container_width=True, config={"displayModeBar": False}, theme=None)
        else:
            ui.html_block(ui.empty_state("No predictions yet", "Run an analysis on the Retinopathy Detection page and your activity will appear here.", "activity", True))
    with right, ui.card("donut"):
        ui.card_title("Outcome split", "Share of DR vs. no DR", "layers")
        if total:
            st.plotly_chart(charts.outcome_donut(neg, pos, p), use_container_width=True, config={"displayModeBar": False}, theme=None)
        else:
            ui.html_block(ui.empty_state("Nothing to show", "The split appears after your first prediction.", "layers", True))

    st.write("")
    left, right = st.columns(2, gap="medium")
    with left, ui.card("probs"):
        ui.card_title("Probability distribution", "How confident the model was across your predictions", "chart")
        if total and h["p_dr"].notna().any():
            st.plotly_chart(charts.probability_hist(h.dropna(subset=["p_dr"]), p), use_container_width=True, config={"displayModeBar": False}, theme=None)
        else:
            ui.html_block(ui.empty_state("No data yet", "Probabilities are recorded with each prediction.", "chart", True))
    with right, ui.card("recent"):
        ui.card_title("Recent activity", "Your latest predictions", "clock")
        if total:
            rows = []
            for _, r in h.sort_values("timestamp", ascending=False).head(6).iterrows():
                is_pos = int(r["prediction"]) == 1
                col = "var(--bad)" if is_pos else "var(--good)"
                rows.append(f'<div class="act"><span class="ai" style="background:color-mix(in srgb,{col} 16%,transparent);color:{col}">{ui.icon("alert" if is_pos else "check", 17)}</span>'
                            f'<div><div class="at">{"DR detected" if is_pos else "No DR"}</div><div class="as">{r["source"]} · {r["timestamp"]:%b %d, %H:%M}</div></div>'
                            f'<div class="ap">{r["p_dr"] * 100:.1f}%</div></div>')
            ui.html_block("".join(rows))
            if st.button("Clear activity log", icon=":material/delete:", key="clear_hist"):
                history.clear()
                st.toast("Activity log cleared", icon=":material/check_circle:")
                st.rerun()
        else:
            ui.html_block(ui.empty_state("No activity yet", "Predictions you run will be listed here.", "clock", True))
