import streamlit as st

from .. import services, ui
from ..config import APP_NAME, DISCLAIMER, PROJECT_CREDITS, TEAM


def _section(title: str, icon_name: str, body: str):
    with ui.card("about-" + title.lower().replace(" ", "-")):
        ui.card_title(title, "", icon_name)
        ui.html_block(f'<div style="color:var(--muted);font-size:.92rem;line-height:1.65">{body}</div>')


def render():
    m = services.get_metrics()
    ds = m["dataset"] if m else None
    ui.html_block(f'<div class="hero"><h2>{APP_NAME}</h2><p>A machine-learning project that estimates whether a retinal examination shows signs of diabetic retinopathy, '
                  'using numeric features extracted from fundus images.</p></div>')
    st.write("")
    ui.html_block(ui.callout(f"<b>Please note.</b> {DISCLAIMER}", "warn", "shield"))
    st.write("")
    a, b = st.columns(2, gap="medium")
    with a:
        _section("Problem statement", "target",
                 "Diabetic retinopathy damages the blood vessels of the retina and is a leading cause of preventable vision loss. Screening large numbers of patients is slow and "
                 "needs specialists. This project explores whether classic machine-learning models can flag likely cases from measurements already extracted from retinal images, "
                 "so that people who need attention are reviewed sooner.")
    with b:
        _section("Dataset", "database",
                 (f"{ds['rows']:,} records after removing {ds['duplicates_removed']} duplicate(s), each with {ds['n_features']} numeric image-derived features and a binary label "
                  f"(0 = no DR, 1 = DR). Class counts: {ds['class_counts'].get('0', 0)} / {ds['class_counts'].get('1', 0)}." if ds else
                  "Each record holds numeric features extracted from a retinal image and a binary label (0 = no DR, 1 = DR). Train the model to see exact counts here."))
    st.write("")
    a, b = st.columns(2, gap="medium")
    with a:
        sp = m["split"] if m else None
        split_txt = f": {sp['train']} / {sp['validation']} / {sp['test']} records" if sp else ""
        _section("Methodology", "layers",
                 "<ol style='padding-left:1.1rem;margin:0'><li>Clean the data: parse the class label and drop duplicate rows.</li>"
                 f"<li>Split it into stratified train / validation / test sets (70 / 15 / 15, <code>random_state=42</code>){split_txt}.</li>"
                 "<li>Compare hyper-parameters on the validation set and check each setting for under- or over-fitting.</li>"
                 "<li>Train the three final models on the training set and score them once on the untouched test set.</li>"
                 "<li>Select <b>Logistic Regression</b> as the final model and save it with its feature list and training ranges.</li></ol>")
    with b:
        _section("Models used", "cpu",
                 "<b>Logistic Regression (final)</b>: standardised features, <code>C=100</code>. It gives calibrated probabilities and readable coefficients.<br>"
                 "<b>K-Nearest Neighbours</b>: standardised features, <code>k=50</code>.<br>"
                 "<b>Decision Tree (ID3)</b>: entropy criterion, <code>max_depth=4</code>.")
    st.write("")
    a, b = st.columns(2, gap="medium")
    with a:
        chips = " ".join(ui.badge(t, "accent") for t in ["Python", "scikit-learn", "pandas", "NumPy", "Plotly", "Streamlit", "Pillow", "joblib"])
        with ui.card("tech"):
            ui.card_title("Technologies", "", "layers")
            ui.html_block(f'<div style="display:flex;flex-wrap:wrap;gap:.5rem">{chips}</div>')
    with b, ui.card("team"):
        ui.card_title("Team and credits", "", "users")
        credit = "".join(f'<div class="rr" style="display:flex;justify-content:space-between;padding:.2rem 0;color:var(--muted)"><span>{k.title()}</span><b style="color:var(--text)">{v}</b></div>'
                         for k, v in PROJECT_CREDITS.items() if v)
        members = "".join(f'<div class="act"><span class="ai" style="background:var(--accent_soft);color:var(--accent)">{ui.icon("users", 17)}</span>'
                          f'<div><div class="at">{t["name"]}</div><div class="as">{t.get("role", "")}</div></div></div>' for t in TEAM)
        if credit or members:
            ui.html_block(credit + members)
        else:
            ui.html_block(ui.empty_state("Add your team", "Edit <code>TEAM</code> and <code>PROJECT_CREDITS</code> in <code>src/config.py</code> to show names, roles and course details here.", "users", True))
