"""Tema visual SIGCF v6 — Lovable + Inter (compartilhado entre apps Streamlit)."""
from __future__ import annotations

import streamlit as st

KICKER_DEFAULT = "Santa Virgínia Agropecuária e Florestal LTDA"

SIGCF_THEME_CSS = """
:root{
 --sigcf-bg:#0a1409;--sigcf-card:#0f1f12;--sigcf-border:#2a4030;
 --sigcf-text:#e8edd0;--sigcf-label:#8aab80;--sigcf-green:#6fcf60;
 --sigcf-gold:#ffd966;--sigcf-ouro:#c9a227;
 --sigcf-navy-a:#0a1628;--sigcf-navy-b:#0d2040;
 --sigcf-font:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;
 --sigcf-shadow-sm:0 2px 8px rgba(0,0,0,.18),0 1px 0 rgba(111,207,96,.06);
 --sigcf-shadow-md:0 6px 22px rgba(0,0,0,.28),0 0 0 1px rgba(42,64,48,.6);
}
html,body,[class*="css"]{
 font-family:var(--sigcf-font)!important;
 -webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;}
table,.sigcf-table-wrap,[data-testid="stMetricValue"],
[data-testid="stDataFrame"],[data-testid="stTable"]{
 font-family:var(--sigcf-font)!important;}
[data-testid="stAppViewContainer"]{background:var(--sigcf-bg);padding-top:0!important;}
[data-testid="stSidebar"]{background:#111c10;border-right:1px solid var(--sigcf-border);}
header[data-testid="stHeader"]{
 height:0!important;min-height:0!important;max-height:0!important;
 padding:0!important;margin:0!important;overflow:hidden!important;
 visibility:hidden!important;display:none!important;background:transparent!important;}
section[data-testid="stMain"] > div{padding-top:0!important;}
[data-testid="stMainBlockContainer"]{padding-top:0.15rem!important;}
h1,h2,h3,h4,p,span,label{color:var(--sigcf-text);}
h1,h2,h3,h4{
 font-family:var(--sigcf-font)!important;font-weight:700;
 letter-spacing:0.08em;text-transform:uppercase;}
.stCaption,[data-testid="stCaptionContainer"] p{
 color:var(--sigcf-ouro)!important;font-family:var(--sigcf-font)!important;
 letter-spacing:0.1em;text-transform:uppercase!important;font-size:12px!important;}

/* Cabeçalho legado (apps antigos) */
.sigcf-header-band{
 background:linear-gradient(145deg,var(--sigcf-navy-a) 0%,var(--sigcf-navy-b) 100%);
 border:1px solid rgba(201,162,39,.35);border-bottom:2px solid var(--sigcf-green);
 border-radius:12px;padding:16px 20px;margin:0 0 24px;
 box-shadow:0 6px 24px rgba(0,0,0,.35);}
.sigcf-header-inner{display:flex;align-items:center;gap:18px;flex-wrap:wrap;}
.sigcf-header-text{flex:1;min-width:220px;}
.sigcf-kicker{
 font-size:11px;color:var(--sigcf-label);letter-spacing:0.16em;
 text-transform:uppercase;margin:0 0 6px;font-weight:600;}
.sigcf-title{
 font-size:1.75rem;color:var(--sigcf-text)!important;font-weight:700;
 letter-spacing:0.08em;text-transform:uppercase;margin:0;line-height:1.15;}
.sigcf-sub{
 font-size:11px;color:var(--sigcf-label)!important;letter-spacing:0.1em;
 text-transform:uppercase;margin:6px 0 0;font-weight:600;line-height:1.45;}

/* Navbar SaaS — painel compacto */
.sigcf-navbar{
 display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
 width:100%;box-sizing:border-box;
 background:linear-gradient(180deg,rgba(10,22,40,.94) 0%,rgba(15,31,18,.97) 100%);
 border:1px solid var(--sigcf-border);border-top:none;
 border-bottom:2px solid var(--sigcf-green);border-radius:0 0 10px 10px;
 padding:6px 14px;margin:0 0 8px;min-height:42px;
 box-shadow:var(--sigcf-shadow-sm);}
/* Navbar executiva — painéis leitura (uma linha, sem banner) */
.sigcf-navbar-exec{
 background:linear-gradient(90deg,rgba(10,20,12,.98) 0%,rgba(12,24,18,.96) 55%,rgba(10,18,28,.97) 100%);
 border:0;border-bottom:1px solid rgba(42,64,48,.9);
 border-radius:0;padding:4px 12px;margin:0 0 6px;min-height:34px;
 box-shadow:none;}
.sigcf-navbar-exec .sigcf-navbar-title{
 font-size:13px;font-weight:600;letter-spacing:.04em;text-transform:none;}
.sigcf-navbar-exec .sigcf-navbar-meta{
 font-size:9px;letter-spacing:.08em;opacity:.88;max-width:min(42vw,420px);}
.sigcf-navbar-exec .logo-frame{border-width:1px;padding:1px 3px;border-radius:6px;}
.sigcf-navbar-exec .logo-frame img{max-height:26px;}
.sigcf-navbar-brand{display:flex;align-items:center;gap:10px;min-width:0;flex:1;}
.sigcf-navbar-title{
 font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;
 color:var(--sigcf-text)!important;margin:0;line-height:1.2;white-space:nowrap;
 overflow:hidden;text-overflow:ellipsis;}
.sigcf-navbar-meta{
 font-size:10px;color:var(--sigcf-label);letter-spacing:.09em;text-transform:uppercase;
 font-weight:600;text-align:right;line-height:1.3;flex-shrink:1;max-width:min(48vw,520px);}
.sigcf-navbar .logo-frame{background:transparent;border:1px solid var(--sigcf-ouro);
 border-radius:8px;padding:2px 4px;display:inline-flex;align-items:center;}
.sigcf-navbar .logo-frame img{display:block;border-radius:6px;max-height:30px;width:auto;height:auto;}

.logo-frame{background:transparent;border:2px solid var(--sigcf-ouro);
 border-radius:12px;padding:5px;display:inline-block;box-shadow:none;}
.logo-frame img{display:block;border-radius:8px;}

.sec{
 font-family:var(--sigcf-font)!important;font-size:12px;font-weight:700;
 letter-spacing:0.14em;text-transform:uppercase;color:var(--sigcf-gold);
 border-left:4px solid var(--sigcf-green);padding-left:10px;margin:8px 0 12px;}

/* Labels de campos — maiúsculas + verde claro (corpo do painel) */
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] span,
.stTextInput label p,.stNumberInput label p,.stSelectbox label p,
.stDateInput label p,.stTextArea label p{
 color:var(--sigcf-label)!important;font-family:var(--sigcf-font)!important;
 font-size:11px!important;font-weight:600!important;
 letter-spacing:0.1em!important;text-transform:uppercase!important;}

/* Subtítulos de bloco — ouro só nos títulos de seção interna */
.stMarkdown p strong,
[data-testid="stMarkdownContainer"] p strong{
 color:var(--sigcf-gold)!important;font-family:var(--sigcf-font)!important;
 font-weight:700!important;letter-spacing:0.12em!important;
 text-transform:uppercase!important;font-size:13px!important;}

.stTextInput input,.stNumberInput input,.stTextArea textarea,
[data-testid="stDateInput"] input{
 background:#dce6d2!important;color:#1a2818!important;
 border:1px solid var(--sigcf-border)!important;border-radius:8px!important;
 font-family:var(--sigcf-font)!important;}
.stTextInput input:focus,.stNumberInput input:focus,.stTextArea textarea:focus,
[data-testid="stDateInput"] input:focus{
 border-color:var(--sigcf-green)!important;box-shadow:0 0 0 2px rgba(111,207,96,.45)!important;}
div[data-baseweb="select"] > div{
 background:#dce6d2!important;border:1px solid var(--sigcf-border)!important;
 color:#1a2818!important;border-radius:8px!important;
 font-family:var(--sigcf-font)!important;}
div[data-baseweb="select"] div{color:#1a2818!important;}
div[data-baseweb="select"] svg{fill:#4a6644!important;}
ul[data-testid="stSelectboxVirtualDropdown"],
div[data-baseweb="popover"] ul{background:#e8edd0!important;}
div[data-baseweb="popover"] li{color:#1a2818!important;font-family:var(--sigcf-font)!important;}
[data-testid="stNumberInput"] button{
 background:#cdd9c4!important;border-color:var(--sigcf-border)!important;color:#1a2818!important;}
[data-testid="stForm"]{
 background:var(--sigcf-card)!important;border:1px solid var(--sigcf-border)!important;
 border-radius:14px;padding:14px 18px;
 box-shadow:var(--sigcf-shadow-sm)!important;}
[data-testid="stVerticalBlockBorderWrapper"]{
 background:var(--sigcf-card)!important;border-color:var(--sigcf-border)!important;
 border-radius:14px!important;box-shadow:var(--sigcf-shadow-sm)!important;
 overflow:hidden;}
div[data-testid="stMetric"]{
 background:var(--sigcf-card);border:1px solid var(--sigcf-green);
 border-left:4px solid var(--sigcf-green);border-radius:12px;padding:14px 18px;
 box-shadow:var(--sigcf-shadow-md);}
div[data-testid="stMetric"] label{
 color:var(--sigcf-label)!important;font-family:var(--sigcf-font)!important;
 font-size:11px!important;letter-spacing:0.12em!important;text-transform:uppercase!important;}
div[data-testid="stMetricValue"]{
 color:var(--sigcf-gold)!important;font-family:var(--sigcf-font)!important;
 font-weight:700!important;font-size:1.6rem!important;}

.stTabs [data-baseweb="tab-list"]{
 background:linear-gradient(180deg,var(--sigcf-navy-b) 0%,var(--sigcf-card) 100%);
 border-bottom:2px solid var(--sigcf-green)!important;gap:4px;
 padding:8px 10px 0;border-radius:0 0 10px 10px;margin-top:0;}
.stTabs [data-baseweb="tab"],
.stTabs button[data-baseweb="tab"]{
 color:var(--sigcf-label)!important;font-family:var(--sigcf-font)!important;
 font-weight:700;letter-spacing:0.12em;text-transform:uppercase;
 font-size:12px!important;border-bottom:3px solid transparent!important;
 padding-bottom:10px!important;background:transparent!important;}
.stTabs [data-baseweb="tab"]:hover,
.stTabs button[data-baseweb="tab"]:hover{color:var(--sigcf-gold)!important;}
.stTabs button[data-baseweb="tab"][aria-selected="true"],
.stTabs [data-baseweb="tab"][aria-selected="true"]{
 color:var(--sigcf-gold)!important;
 border-bottom:3px solid var(--sigcf-green)!important;}
.stTabs [data-baseweb="tab-highlight"]{
 background-color:var(--sigcf-green)!important;height:3px!important;
 bottom:0!important;}
.stTabs [data-baseweb="tab-border"]{
 background-color:var(--sigcf-border)!important;height:1px!important;}
.stTabs button[data-baseweb="tab"] p,
.stTabs [data-baseweb="tab"] p{color:inherit!important;font-size:12px!important;
 letter-spacing:0.12em!important;text-transform:uppercase!important;}
[data-testid="stTabs"]{margin-top:8px;margin-bottom:14px;}
[data-testid="stExpander"]{
 background:var(--sigcf-card)!important;border:1px solid var(--sigcf-border)!important;
 border-radius:14px!important;box-shadow:var(--sigcf-shadow-md)!important;
 overflow:hidden;}
[data-testid="stExpander"] details,
[data-testid="stExpander"] > div{border-radius:14px;}
[data-testid="stExpander"] summary{
 color:var(--sigcf-gold)!important;font-family:var(--sigcf-font)!important;
 text-transform:uppercase;letter-spacing:0.08em;font-weight:600;}
.stButton button,[data-testid="stFormSubmitButton"] button,[data-testid="stDownloadButton"] button,
.stTextInput input,.stNumberInput input,[data-testid="stDateInput"] input,
div[data-baseweb="select"] > div{
 transition:border-color .18s ease,background .18s ease,box-shadow .18s ease,color .18s ease;}
/* Botões secundários — contorno verde */
.main .stButton > button{
 background:rgba(15,31,18,.88)!important;color:var(--sigcf-text)!important;
 border:1px solid var(--sigcf-green)!important;
 font-family:var(--sigcf-font)!important;font-weight:700;letter-spacing:0.12em;
 text-transform:uppercase;border-radius:8px;font-size:0.76rem!important;
 padding:0.45rem 0.85rem!important;min-height:2.25rem!important;}
.main .stButton > button:hover{
 background:rgba(111,207,96,.14)!important;border-color:var(--sigcf-ouro)!important;}
.main .stButton > button p{color:var(--sigcf-text)!important;
 font-size:0.76rem!important;letter-spacing:0.12em!important;}
/* Botões principais — verde + borda ouro */
[data-testid="stFormSubmitButton"] button,[data-testid="stDownloadButton"] button{
 background:linear-gradient(180deg,#5aad4f,#4a9e3f)!important;color:#fff!important;
 border:2px solid var(--sigcf-ouro)!important;
 font-family:var(--sigcf-font)!important;font-weight:700;letter-spacing:0.12em;
 text-transform:uppercase;border-radius:8px;font-size:0.82rem!important;
 padding:0.55rem 1rem!important;min-height:2.5rem!important;
 box-shadow:0 2px 14px rgba(0,0,0,.28)!important;}
[data-testid="stFormSubmitButton"] button:hover,[data-testid="stDownloadButton"] button:hover{
 background:linear-gradient(180deg,#4a9e3f,#3d8534)!important;
 border-color:var(--sigcf-gold)!important;
 box-shadow:0 4px 18px rgba(111,207,96,.18)!important;}
[data-testid="stFormSubmitButton"] button p,[data-testid="stDownloadButton"] button p{
 color:#ffffff!important;font-size:0.82rem!important;letter-spacing:0.12em!important;}
hr,.sigcf-op-sep{
 border:none!important;height:1px!important;margin:20px 0!important;
 background:linear-gradient(90deg,transparent,var(--sigcf-border) 20%,var(--sigcf-green) 50%,var(--sigcf-border) 80%,transparent)!important;}
.sigcf-op-sep{display:block;width:100%;}
.sigcf-footer{
 text-align:center;color:var(--sigcf-label)!important;font-size:10px!important;
 letter-spacing:0.16em;text-transform:uppercase;padding:18px 0 6px;
 border-top:1px solid var(--sigcf-border);margin-top:28px;}
[data-testid="stAlert"]{
 border-radius:10px!important;font-family:var(--sigcf-font)!important;
 background:var(--sigcf-card)!important;border:1px solid var(--sigcf-border)!important;}
[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:var(--sigcf-text)!important;
 font-size:12px!important;letter-spacing:0.04em;}
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]),
.stAlert[data-baseweb="notification"]{
 border-color:var(--sigcf-green)!important;
 background:rgba(15,31,18,.95)!important;}
[data-testid="stMetric"]{transition:box-shadow .22s ease,transform .22s ease;}
div[data-testid="stMetric"]:hover{
 box-shadow:0 8px 28px rgba(0,0,0,.34),0 0 0 1px rgba(111,207,96,.4);}
.main .block-container{padding-top:0.15rem!important;padding-bottom:2rem;max-width:1180px;}
.sigcf-table-wrap{
 border:1px solid var(--sigcf-border)!important;border-radius:12px;
 box-shadow:var(--sigcf-shadow-md);overflow:hidden;}
.sigcf-table-wrap table{
 width:100%;border-collapse:collapse;background:var(--sigcf-card);
 font-family:var(--sigcf-font)!important;font-size:12px;line-height:1.45;}
.sigcf-table-wrap thead th{
 padding:10px 12px;background:#1a2818;color:var(--sigcf-gold);
 font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;
 border-bottom:2px solid var(--sigcf-border);white-space:nowrap;
 position:sticky;top:0;z-index:1;}
.sigcf-table-wrap tbody td{
 padding:9px 12px;color:var(--sigcf-text);border-bottom:1px solid var(--sigcf-border);
 white-space:nowrap;font-variant-numeric:tabular-nums;}
.sigcf-table-wrap tbody tr:nth-child(even) td{background:rgba(17,28,16,.55);}
.sigcf-table-wrap tbody tr:hover td{background:rgba(111,207,96,.1);}
.sigcf-table-wrap tbody tr:last-child td{border-bottom:none;}
.sigcf-table-scroll::-webkit-scrollbar{height:6px;width:6px;}
.sigcf-table-scroll::-webkit-scrollbar-thumb{background:var(--sigcf-green);border-radius:4px;}
.sigcf-table-scroll::-webkit-scrollbar-track{background:var(--sigcf-card);}
[data-testid="stDataFrame"],
[data-testid="stDataFrame"] > div{
 border-radius:12px!important;overflow:hidden;
 box-shadow:var(--sigcf-shadow-sm)!important;}
[data-testid="stDataFrame"] [data-testid="glideDataEditor"]{
 font-family:var(--sigcf-font)!important;
 background:var(--sigcf-card)!important;}
#MainMenu{visibility:hidden;}
footer{visibility:hidden;}
[data-testid="stToolbar"]{visibility:hidden;}
[data-testid="stDecoration"]{display:none;}

/* Força verde na aba ativa — anula vermelho padrão Streamlit */
.stTabs [data-baseweb="tab-highlight"],
div[data-testid="stTabs"] [data-baseweb="tab-highlight"]{
 background-color:var(--sigcf-green)!important;background:var(--sigcf-green)!important;}
.stTabs [data-baseweb="tab-list"] [role="tab"][aria-selected="true"]{
 box-shadow:inset 0 -3px 0 0 var(--sigcf-green)!important;}
.ctx-box{background:var(--sigcf-card);border:1px solid var(--sigcf-border);border-radius:14px;
 padding:14px 16px;margin-bottom:12px;box-shadow:var(--sigcf-shadow-sm);}

div[data-testid="stCheckbox"] label span{color:var(--sigcf-text)!important;}

"""


def inject_theme(extra_css: str = "") -> None:
    font = "@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');"
    st.markdown(f"<style>{font}{SIGCF_THEME_CSS}{extra_css or ''}</style>", unsafe_allow_html=True)


def render_navbar(
    logo_html_fn,
    title: str,
    subtitle: str | None = None,
    logo_width: int = 40,
    *,
    compact: bool = False,
) -> None:
    """Barra superior compacta (painel SaaS) — sem banner alto."""
    nav_class = "sigcf-navbar sigcf-navbar-exec" if compact else "sigcf-navbar"
    sub_html = f'<div class="sigcf-navbar-meta">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f'<nav class="{nav_class}" aria-label="Navegação principal">'
        f'<div class="sigcf-navbar-brand">{logo_html_fn(logo_width)}'
        f'<span class="sigcf-navbar-title">{title}</span></div>'
        f"{sub_html}"
        f"</nav>",
        unsafe_allow_html=True,
    )


def render_header(
    logo_html_fn,
    title: str,
    subtitle: str,
    kicker: str = KICKER_DEFAULT,
    logo_width: int = 118,
    extra_html: str = "",
) -> None:
    st.markdown(
        f'<div class="sigcf-header-band">'
        f'<div class="sigcf-header-inner">'
        f"{logo_html_fn(logo_width)}"
        f'<div class="sigcf-header-text">'
        f'<div class="sigcf-kicker">{kicker}</div>'
        f'<h1 class="sigcf-title">{title}</h1>'
        f'<p class="sigcf-sub">{subtitle}</p>'
        f"{extra_html or ''}"
        f"</div></div></div>",
        unsafe_allow_html=True,
    )


def render_footer(text: str) -> None:
    st.markdown(f'<div class="sigcf-footer">{text}</div>', unsafe_allow_html=True)


def dark_table(df, height: int = 320) -> None:
    if df.empty:
        st.info("Nenhum registro.")
        return
    rows = "".join(
        "<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>"
        for _, row in df.iterrows()
    )
    headers = "".join(f"<th>{c}</th>" for c in df.columns)
    st.markdown(
        f'<div class="sigcf-table-wrap sigcf-table-scroll" style="overflow-x:auto;">'
        f'<div class="sigcf-table-scroll" style="max-height:{height}px;overflow-y:auto;">'
        f"<table><thead><tr>{headers}</tr></thead>"
        f"<tbody>{rows}</tbody></table></div></div>",
        unsafe_allow_html=True,
    )
