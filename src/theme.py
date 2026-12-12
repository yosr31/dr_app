"""Design tokens and the CSS that themes the whole app (dark / light)."""
from __future__ import annotations

import streamlit as st

PALETTES = {
    "dark": dict(
        bg="#0A0F1E", sidebar="#0D1326", card="#131A30", card2="#1A2340", input="#0F1629",
        border="rgba(140,158,255,0.14)", border_strong="rgba(140,158,255,0.30)",
        text="#E9EDF9", muted="#97A3C6", faint="#6B7799",
        accent="#5B8CFF", accent2="#8B5CF6", accent_soft="rgba(91,140,255,0.14)",
        good="#38A998", bad="#E07B3A", warn="#E3B341",
        good_soft="rgba(56,169,152,0.16)", bad_soft="rgba(224,123,58,0.16)", warn_soft="rgba(227,179,65,0.16)",
        shadow="0 1px 2px rgba(0,0,0,.35), 0 10px 30px -12px rgba(0,0,0,.55)",
        hero="radial-gradient(900px 300px at 85% -20%, rgba(139,92,246,.28), transparent 60%),"
             "radial-gradient(700px 300px at 0% 0%, rgba(91,140,255,.22), transparent 60%)",
        grid="rgba(151,163,198,0.14)",
        models={"Logistic Regression": "#5B8CFF", "KNN": "#C98A1F", "Decision Tree (ID3)": "#A070E0"},
    ),
    "light": dict(
        bg="#F3F6FC", sidebar="#FFFFFF", card="#FFFFFF", card2="#F5F7FD", input="#FFFFFF",
        border="rgba(30,50,110,0.11)", border_strong="rgba(30,50,110,0.24)",
        text="#0F172A", muted="#55627F", faint="#8591AC",
        accent="#2F66DB", accent2="#7C3AED", accent_soft="rgba(47,102,219,0.10)",
        good="#0E8F82", bad="#D9622B", warn="#B7791F",
        good_soft="rgba(14,143,130,0.11)", bad_soft="rgba(217,98,43,0.11)", warn_soft="rgba(183,121,31,0.12)",
        shadow="0 1px 2px rgba(20,40,90,.06), 0 10px 28px -14px rgba(20,40,90,.22)",
        hero="radial-gradient(900px 300px at 85% -20%, rgba(124,58,237,.12), transparent 60%),"
             "radial-gradient(700px 300px at 0% 0%, rgba(47,102,219,.13), transparent 60%)",
        grid="rgba(85,98,127,0.16)",
        models={"Logistic Regression": "#2F66DB", "KNN": "#B7791F", "Decision Tree (ID3)": "#7C3AED"},
    ),
}


def current() -> str:
    return st.session_state.get("theme", "dark")


def palette() -> dict:
    return PALETTES[current()]


def init_theme() -> None:
    """Read the theme once (URL param survives a browser refresh), then keep it in session state."""
    if "theme" not in st.session_state:
        t = st.query_params.get("theme", "dark")
        st.session_state["theme"] = t if t in PALETTES else "dark"
    st.query_params["theme"] = st.session_state["theme"]


def toggle_theme() -> None:
    st.session_state["theme"] = "light" if current() == "dark" else "dark"
    st.query_params["theme"] = st.session_state["theme"]


_STATIC_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Sora:wght@500;600;700&display=swap');

html, body, .stApp, button, input, textarea, select { font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif !important; }
.stApp { background: var(--bg); color: var(--text); }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { color: var(--text); }
h1, h2, h3, h4 { font-family: 'Sora', 'Inter', sans-serif !important; color: var(--text) !important; letter-spacing: -0.015em; }
a { color: var(--accent); }

/* chrome */
header[data-testid="stHeader"] { background: transparent; height: 2.2rem; pointer-events: none; }
header[data-testid="stHeader"] button, header[data-testid="stHeader"] a, [data-testid="stExpandSidebarButton"] { pointer-events: auto; }
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], #MainMenu, footer { display: none !important; }
.block-container { padding: 1.2rem 2.2rem 4rem !important; max-width: 1280px; }
@media (max-width: 760px) { .block-container { padding: 1rem 1rem 3rem !important; } }

/* sidebar */
section[data-testid="stSidebar"] { background: var(--sidebar); border-right: 1px solid var(--border); }
section[data-testid="stSidebar"] > div { padding-top: .6rem; }
[data-testid="stSidebarNav"] { display: none; }
[data-testid="stPageLink-NavLink"] { border-radius: 11px; padding: .62rem .8rem; color: var(--muted) !important; transition: background .18s, color .18s, transform .18s; border: 1px solid transparent; }
[data-testid="stPageLink-NavLink"], [data-testid="stPageLink-NavLink"] * { color: var(--muted) !important; }
[data-testid="stPageLink-NavLink"] p { font-weight: 500; font-size: .93rem; }
[data-testid="stPageLink-NavLink"]:hover, [data-testid="stPageLink-NavLink"]:hover * { color: var(--text) !important; }
[data-testid="stPageLink-NavLink"][aria-current="page"], [data-testid="stPageLink-NavLink"][aria-current="page"] * { color: var(--accent) !important; }
[data-testid="stPageLink-NavLink"]:hover { background: var(--accent_soft_hover); color: var(--text) !important; transform: translateX(2px); }
[data-testid="stPageLink-NavLink"][aria-current="page"] { background: var(--accent_soft); color: var(--accent) !important; border-color: var(--border); }
[data-testid="stPageLink-NavLink"][aria-current="page"] p { font-weight: 600; }

/* brand */
.brand { display:flex; align-items:center; gap:.7rem; padding:.4rem .5rem 1.2rem; }
.brand-mark { width:38px; height:38px; border-radius:12px; display:grid; place-items:center; color:#fff;
  background: linear-gradient(135deg, var(--accent), var(--accent2)); box-shadow: 0 8px 20px -8px var(--accent); }
.brand-name { font-family:'Sora',sans-serif; font-weight:700; font-size:1.08rem; color:var(--text); line-height:1.1; }
.brand-sub { font-size:.72rem; color:var(--faint); margin-top:2px; }
.side-foot { margin-top:1.4rem; padding:.9rem; border-radius:14px; background:var(--card2); border:1px solid var(--border); font-size:.76rem; color:var(--muted); line-height:1.5; }
.side-foot b { color:var(--text); }

/* top bar */
.topbar-title { font-family:'Sora',sans-serif; font-size:1.55rem; font-weight:700; color:var(--text); line-height:1.15; }
.topbar-sub { color:var(--muted); font-size:.9rem; margin-top:.2rem; }
.status-chip { display:inline-flex; align-items:center; gap:.45rem; padding:.38rem .75rem; border-radius:999px; font-size:.78rem; font-weight:500;
  background:var(--card); border:1px solid var(--border); color:var(--muted); white-space:nowrap; }
.status-chip .dot { width:8px; height:8px; border-radius:50%; background:var(--good); box-shadow:0 0 0 3px var(--good_soft); }
.status-chip.off .dot { background:var(--warn); box-shadow:0 0 0 3px var(--warn_soft); }

/* cards */
[class*="st-key-card"] { background:var(--card); border:1px solid var(--border); border-radius:18px; padding:1.2rem 1.3rem !important;
  box-shadow:var(--shadow); transition: border-color .2s, transform .2s, box-shadow .2s; }
[class*="st-key-card"]:hover { border-color: var(--border_strong); }
.card-title { font-family:'Sora',sans-serif; font-weight:600; font-size:1.02rem; color:var(--text); margin:0 0 .5rem; display:flex; align-items:center; gap:.5rem; }
.card-title + .card-sub { margin-top:-.35rem; }
.card-sub { color:var(--muted); font-size:.84rem; margin-bottom:.8rem; }
.step { width:24px; height:24px; border-radius:8px; display:inline-grid; place-items:center; font-size:.78rem; font-weight:700; color:#fff;
  background:linear-gradient(135deg,var(--accent),var(--accent2)); }

/* KPI */
.kpi { background:var(--card); border:1px solid var(--border); border-radius:18px; padding:1.1rem 1.2rem; box-shadow:var(--shadow);
  transition: transform .2s, border-color .2s; height:100%; position:relative; overflow:hidden; }
.kpi:hover { transform: translateY(-2px); border-color: var(--border_strong); }
.kpi-top { display:flex; justify-content:space-between; align-items:center; }
.kpi-label { color:var(--muted); font-size:.82rem; font-weight:500; }
.kpi-icon { width:34px; height:34px; border-radius:10px; display:grid; place-items:center; }
.kpi-value { font-family:'Sora',sans-serif; font-size:2rem; font-weight:700; color:var(--text); margin-top:.55rem; line-height:1.1; }
.kpi-sub { color:var(--faint); font-size:.78rem; margin-top:.35rem; }
.kpi-bar { height:5px; border-radius:99px; background:var(--card2); margin-top:.7rem; overflow:hidden; }
.kpi-bar > span { display:block; height:100%; border-radius:99px; transition: width .6s ease; }

/* hero */
.hero { position:relative; overflow:hidden; border-radius:22px; padding:1.7rem 1.8rem; background:var(--card); background-image:var(--hero);
  border:1px solid var(--border); box-shadow:var(--shadow); }
.hero h2 { margin:0 0 .4rem; font-size:1.6rem; }
.hero p { color:var(--muted); max-width:560px; margin:0; font-size:.95rem; line-height:1.55; }

/* badges & pills */
.badge { display:inline-flex; align-items:center; gap:.35rem; padding:.2rem .6rem; border-radius:999px; font-size:.72rem; font-weight:600; }
.badge.accent { background:var(--accent_soft); color:var(--accent); }
.badge.good { background:var(--good_soft); color:var(--good); }
.badge.bad { background:var(--bad_soft); color:var(--bad); }
.badge.warn { background:var(--warn_soft); color:var(--warn); }
.badge.muted { background:var(--card2); color:var(--muted); border:1px solid var(--border); }

/* callouts */
.callout { display:flex; gap:.75rem; padding:.85rem 1rem; border-radius:14px; border:1px solid var(--border); background:var(--card2); font-size:.87rem; line-height:1.5; color:var(--muted); }
.callout b { color:var(--text); }
.callout .ci { flex:none; margin-top:1px; }
.callout.info { background:var(--accent_soft); border-color:transparent; } .callout.info .ci { color:var(--accent); }
.callout.good { background:var(--good_soft); border-color:transparent; } .callout.good .ci { color:var(--good); }
.callout.bad { background:var(--bad_soft); border-color:transparent; } .callout.bad .ci { color:var(--bad); }
.callout.warn { background:var(--warn_soft); border-color:transparent; } .callout.warn .ci { color:var(--warn); }

/* empty state */
.empty { text-align:center; padding:2.2rem 1.2rem; border:1.5px dashed var(--border_strong); border-radius:18px; background:var(--card2); }
.empty .ei { width:52px; height:52px; border-radius:16px; margin:0 auto .8rem; display:grid; place-items:center; background:var(--accent_soft); color:var(--accent); }
.empty h4 { margin:0 0 .35rem; font-size:1.05rem; }
.empty p { color:var(--muted); font-size:.88rem; max-width:460px; margin:0 auto; line-height:1.55; }
.empty code, .callout code, .card-sub code { background:var(--card); border:1px solid var(--border); padding:.05rem .4rem; border-radius:6px; font-size:.82rem; color:var(--text); }
.empty.small { padding:1.2rem; } 

/* validation checklist */
.check { display:flex; align-items:center; gap:.65rem; padding:.55rem .1rem; border-bottom:1px solid var(--border); font-size:.86rem; }
.check:last-child { border-bottom:0; }
.check .ct { flex:1; min-width:0; }
.check .cn { font-weight:500; color:var(--text); }
.check .cd { color:var(--muted); font-size:.8rem; margin-top:1px; }
.check .ck { width:22px; height:22px; border-radius:50%; display:grid; place-items:center; flex:none; }
.check .ck.pass { background:var(--good_soft); color:var(--good); } .check .ck.warn { background:var(--warn_soft); color:var(--warn); } .check .ck.fail { background:var(--bad_soft); color:var(--bad); }

/* verdict */
.verdict { border-radius:18px; padding:1.2rem 1.3rem; border:1px solid var(--border); display:flex; gap:1rem; align-items:center; }
.verdict.pos { background:var(--bad_soft); } .verdict.neg { background:var(--good_soft); }
.verdict .vi { width:48px; height:48px; border-radius:15px; display:grid; place-items:center; flex:none; color:#fff; }
.verdict.pos .vi { background:var(--bad); } .verdict.neg .vi { background:var(--good); }
.verdict .vt { font-family:'Sora',sans-serif; font-weight:700; font-size:1.2rem; color:var(--text); line-height:1.2; }
.verdict .vs { color:var(--muted); font-size:.85rem; margin-top:.2rem; }
.probrow { margin:.7rem 0 0; } .probrow .pl { display:flex; justify-content:space-between; font-size:.82rem; color:var(--muted); margin-bottom:.3rem; } .probrow .pl b { color:var(--text); }
.probbar { height:9px; background:var(--card2); border-radius:99px; overflow:hidden; border:1px solid var(--border); } .probbar span { display:block; height:100%; border-radius:99px; }

/* tables */
.tbl-wrap { overflow-x:auto; border:1px solid var(--border); border-radius:14px; }
table.tbl { width:100%; border-collapse:collapse; font-size:.85rem; }
table.tbl th { text-align:left; padding:.65rem .85rem; background:var(--card2); color:var(--muted); font-weight:600; font-size:.76rem; border-bottom:1px solid var(--border); white-space:nowrap; }
table.tbl td { padding:.6rem .85rem; border-bottom:1px solid var(--border); color:var(--text); white-space:nowrap; }
table.tbl tr:last-child td { border-bottom:0; }
table.tbl tbody tr { transition: background .15s; } table.tbl tbody tr:hover { background:var(--accent_soft_hover); }
table.tbl tr.hl td { background:var(--accent_soft); font-weight:600; }
table.tbl td.num, table.tbl th.num { text-align:right; font-variant-numeric: tabular-nums; }

/* activity */
.act { display:flex; align-items:center; gap:.8rem; padding:.65rem 0; border-bottom:1px solid var(--border); }
.act:last-child { border-bottom:0; }
.act .ai { width:34px; height:34px; border-radius:10px; display:grid; place-items:center; flex:none; }
.act .at { font-size:.88rem; font-weight:500; color:var(--text); } .act .as { font-size:.76rem; color:var(--faint); }
.act .ap { margin-left:auto; font-size:.84rem; font-weight:600; color:var(--text); font-variant-numeric: tabular-nums; }

/* record cards */
.rec { background:var(--card2); border:1px solid var(--border); border-radius:14px; padding:.9rem 1rem; transition: transform .2s, border-color .2s; height:100%; }
.rec:hover { transform: translateY(-2px); border-color: var(--border_strong); }
.rec .rh { display:flex; justify-content:space-between; align-items:center; margin-bottom:.55rem; font-size:.8rem; color:var(--muted); font-weight:600; }
.rec .rr { display:flex; justify-content:space-between; font-size:.78rem; color:var(--muted); padding:.12rem 0; } .rec .rr b { color:var(--text); font-weight:500; font-variant-numeric: tabular-nums; }

code { background: var(--card2); border:1px solid var(--border); padding:.05rem .4rem; border-radius:6px; font-size:.82rem; color: var(--text) !important; }
/* streamlit widgets */
[data-testid="stWidgetLabel"] p, label p { color: var(--muted) !important; font-size:.82rem !important; font-weight:500 !important; }
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] { background: var(--input) !important; border-color: var(--border) !important; border-radius: 11px !important; }
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within { border-color: var(--accent) !important; box-shadow: 0 0 0 3px var(--accent_soft) !important; }
input, textarea { color: var(--text) !important; -webkit-text-fill-color: var(--text) !important; background: transparent !important; }
[data-testid="stNumberInputContainer"], [data-testid="stNumberInputContainer"] > div { background: var(--input) !important; border-radius: 11px !important; }
[data-testid="stNumberInputContainer"] { border: 1px solid var(--border); }
[data-testid="stNumberInputContainer"]:focus-within { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent_soft); }
[data-testid="stTooltipIcon"] svg { color: var(--faint) !important; fill: var(--faint) !important; }
[data-baseweb="select"] * { color: var(--text) !important; }
[data-baseweb="select"] svg, [data-testid="stNumberInput"] button svg { fill: var(--muted) !important; color: var(--muted) !important; }
[data-testid="stNumberInput"] button { background: transparent !important; color: var(--muted) !important; }
[data-baseweb="popover"] > div, [data-baseweb="menu"], [data-baseweb="popover"] ul { background: var(--card) !important; border:1px solid var(--border); border-radius: 12px !important; }
[data-baseweb="popover"] li { color: var(--text) !important; } [data-baseweb="popover"] li:hover { background: var(--accent_soft) !important; }

.stTabs [data-baseweb="tab-list"] { gap:.2rem; border-bottom:1px solid var(--border); }
.stTabs [data-baseweb="tab"] { background:transparent; color:var(--muted); font-weight:500; padding:.6rem 1rem; border-radius:10px 10px 0 0; transition: color .15s, background .15s; }
.stTabs [data-baseweb="tab"]:hover { color:var(--text); background: var(--accent_soft_hover); }
.stTabs [aria-selected="true"] { color:var(--accent) !important; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--accent) !important; height:2px; }
.stTabs [data-baseweb="tab-border"] { display:none; }

[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"], [data-testid="stDownloadButton"] button {
  background: var(--card); color: var(--text); border:1px solid var(--border_strong); border-radius:11px; font-weight:500; transition: all .18s; }
[data-testid="stBaseButton-secondary"]:hover, [data-testid="stDownloadButton"] button:hover { border-color: var(--accent); color: var(--accent); transform: translateY(-1px); }
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background: linear-gradient(135deg, var(--accent), var(--accent2)); color:#fff !important; border:0; border-radius:11px; font-weight:600;
  box-shadow: 0 8px 22px -10px var(--accent); transition: transform .18s, box-shadow .18s, filter .18s; }
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover { transform: translateY(-1px); filter: brightness(1.08); box-shadow: 0 12px 26px -10px var(--accent); color:#fff !important; }
[data-testid="stBaseButton-primary"] p, [data-testid="stBaseButton-primaryFormSubmit"] p { color:#fff !important; }
button:focus-visible, a:focus-visible, input:focus-visible { outline: 2px solid var(--accent) !important; outline-offset: 2px; }

[data-testid="stFileUploaderDropzone"] { background: var(--card2) !important; border:1.5px dashed var(--border_strong) !important; border-radius:16px !important; transition: border-color .2s, background .2s; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--accent) !important; background: var(--accent_soft) !important; }
[data-testid="stFileUploaderDropzone"] * { color: var(--muted) !important; }
[data-testid="stFileUploaderDropzone"] button { color: var(--text) !important; border-color: var(--border_strong) !important; background: var(--card) !important; }
[data-testid="stFileUploaderFile"] { background: var(--card) !important; border:1px solid var(--border); border-radius:10px; }
[data-testid="stFileUploaderFile"] * { color: var(--text) !important; }
[data-testid="stFileUploaderFile"] svg { color: var(--muted) !important; fill: var(--muted) !important; }

[data-testid="stExpander"] details { background: var(--card2); border:1px solid var(--border) !important; border-radius:14px !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--text) !important; }
[data-testid="stAlert"] { border-radius:14px; background: var(--card2) !important; border:1px solid var(--border); }
[data-testid="stAlert"] * { color: var(--text) !important; }
[data-testid="stToast"] { background: var(--card) !important; border:1px solid var(--border_strong); border-radius:14px; }
[data-testid="stToast"] * { color: var(--text) !important; }
[data-testid="stSpinner"] p, [data-testid="stSpinner"] * { color: var(--muted) !important; }
[data-testid="stRadio"] label p, [data-testid="stCheckbox"] label p { color: var(--text) !important; font-size:.88rem !important; }
[data-testid="stImage"] img { border-radius:14px; border:1px solid var(--border); }
[data-testid="stCaptionContainer"] * { color: var(--faint) !important; }
hr { border-color: var(--border) !important; }
[data-testid="stPlotlyChart"] { border-radius:12px; }
[data-testid="stMarkdownContainer"] p { line-height:1.6; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
"""


def inject_css() -> None:
    p = palette()
    vars_ = {k: v for k, v in p.items() if k != "models" and isinstance(v, str)}
    vars_["accent_soft_hover"] = p["accent_soft"].replace("0.14", "0.08").replace("0.10", "0.06")
    root = ":root{" + ";".join(f"--{k}:{v}" for k, v in vars_.items()) + "}"
    st.markdown(f"<style>{root}{_STATIC_CSS}</style>", unsafe_allow_html=True)
