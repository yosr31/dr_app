"""RetinaScope: Streamlit entry point.  Run with:  streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="RetinaScope | Diabetic Retinopathy AI", page_icon="👁️", layout="wide",
                   initial_sidebar_state="expanded")

from src import config, nav, services, theme, ui  # noqa: E402
from src.pages import about, dashboard, dataset, detection, performance  # noqa: E402

theme.init_theme()
theme.inject_css()

PAGE_DEFS = [
    ("dashboard", dashboard.render, "Dashboard", ":material/dashboard:", "Overview of model performance and your prediction activity."),
    ("detection", detection.render, "Retinopathy Detection", ":material/visibility:", "Run the Logistic Regression model on extracted retinal features."),
    ("performance", performance.render, "Model Performance", ":material/monitoring:", "Test-set results for Logistic Regression, KNN and Decision Tree."),
    ("dataset", dataset.render, "Dataset Explorer", ":material/database:", "Explore class balance, feature distributions and sample records."),
    ("about", about.render, "About the Project", ":material/info:", "Goals, methodology, models and technologies."),
]
pages = [st.Page(fn, title=title, icon=ico, url_path=key, default=(key == "dashboard"))
         for key, fn, title, ico, _ in PAGE_DEFS]
nav.PAGES.update({d[0]: p for d, p in zip(PAGE_DEFS, pages)})
current = st.navigation(pages, position="hidden")
subtitles = {d[2]: d[4] for d in PAGE_DEFS}

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    ui.html_block(f'<div class="brand"><div class="brand-mark">{ui.icon("eye", 22)}</div>'
                  f'<div><div class="brand-name">{config.APP_NAME}</div><div class="brand-sub">{config.APP_TAGLINE}</div></div></div>')
    for p in pages:
        st.page_link(p)
    ui.html_block('<div class="side-foot"><b>Educational project.</b><br>Not a medical device. Results are not a diagnosis.</div>')

# ---------------------------------------------------------------- top bar
s = services.status()
c1, c2, c3 = st.columns([6, 2.4, 1.5], vertical_alignment="center")
with c1:
    ui.html_block(f'<div class="topbar-title">{current.title}</div><div class="topbar-sub">{subtitles.get(current.title, "")}</div>')
with c2:
    ok = s["model"]
    ui.html_block(f'<div style="text-align:right"><span class="status-chip {"" if ok else "off"}"><span class="dot"></span>'
                  f'{"Logistic Regression ready" if ok else "Model not trained yet"}</span></div>')
with c3:
    dark = theme.current() == "dark"
    st.button("Light mode" if dark else "Dark mode", icon=":material/light_mode:" if dark else ":material/dark_mode:",
              on_click=theme.toggle_theme, use_container_width=True, key="theme_toggle")
st.write("")
current.run()
