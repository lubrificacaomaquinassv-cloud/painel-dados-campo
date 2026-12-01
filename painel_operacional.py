# -*- coding: utf-8 -*-
"""Painel operacional de campo — só leitura. KPI OS oficina (leitura ordem_servico ≥ 09/11)."""
from __future__ import annotations

import sys
from pathlib import Path

_APP_DIR = Path(__file__).resolve().parent
if str(_APP_DIR) not in sys.path:
    sys.path.insert(0, str(_APP_DIR))

import html
from datetime import date
from io import BytesIO

import altair as alt
import pandas as pd
import streamlit as st

# Séries diesel — contraste no dark SIGCF (verde campo × azul posto)
_COLOR_DIESEL_COMBOIO = "#6fcf60"
_COLOR_DIESEL_POSTO = "#4d9fff"
from supabase import create_client

try:
    from pwa_medidas import (
        OS_OFICINA_DESDE,
        carregar_kpi_ordem_servico,
        carregar_medidas,
        datas_disponiveis,
        fmt_br,
        fmt_moeda,
        normalizar_periodo,
    )
except ImportError:
    import importlib

    import pwa_medidas as _pwa_medidas

    importlib.reload(_pwa_medidas)
    OS_OFICINA_DESDE = _pwa_medidas.OS_OFICINA_DESDE
    carregar_kpi_ordem_servico = _pwa_medidas.carregar_kpi_ordem_servico
    carregar_medidas = _pwa_medidas.carregar_medidas
    datas_disponiveis = _pwa_medidas.datas_disponiveis
    fmt_br = _pwa_medidas.fmt_br
    fmt_moeda = _pwa_medidas.fmt_moeda
    normalizar_periodo = _pwa_medidas.normalizar_periodo
from sigcf_auth import exigir_acesso, logo_html
from sigcf_theme import dark_table, inject_theme, render_footer, render_navbar

st.set_page_config(
    page_title="SIGCF — Painel Operacional de Campo",
    page_icon="assets/logo_santa_verginia.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

exigir_acesso("Painel operacional de campo")

PAINEL_CSS = """
[data-testid="stSidebar"],
[data-testid="stSidebarNav"],
[data-testid="collapsedControl"],
section[data-testid="stSidebar"]{
 display:none!important;width:0!important;min-width:0!important;}
.main .block-container{
 max-width:min(1380px,96vw)!important;padding-left:14px!important;padding-right:14px!important;
 padding-top:0!important;padding-bottom:1rem!important;}
[data-testid="column"]{min-width:0!important;}
[data-testid="stMainBlockContainer"]{padding-top:0!important;}
[data-testid="stVerticalBlock"] > div:first-child{padding-top:0!important;}
[data-testid="stVerticalBlock"]{gap:0.25rem!important;}
.element-container:first-of-type{margin-top:0!important;}
.element-container{margin-bottom:0.15rem!important;}
.painel-nav-wrap{margin:0 0 4px!important;}
.kpi-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:0 0 8px;}
@media (max-width:900px){.kpi-grid{grid-template-columns:repeat(2,1fr);}}
.kpi-grid-4{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0 0 8px;}
.kpi-grid-5{grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin:0 0 8px;}
@media (max-width:1000px){.kpi-grid-4{grid-template-columns:repeat(2,minmax(0,1fr));}}
@media (max-width:1180px){.kpi-grid-5{grid-template-columns:repeat(3,minmax(0,1fr));}}
@media (max-width:640px){.kpi-grid-5{grid-template-columns:repeat(2,minmax(0,1fr));}}
.kpi-grid-4 .kpi-card{padding:10px 12px 8px;}
.kpi-grid-4 .kpi-val{font-size:1.32rem;}
.kpi-grid-6{grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin:0 0 6px;}
@media (max-width:1180px){.kpi-grid-6{grid-template-columns:repeat(3,minmax(0,1fr));}}
@media (max-width:640px){.kpi-grid-6{grid-template-columns:repeat(2,minmax(0,1fr));}}
.kpi-grid-6 .kpi-card{padding:10px 11px 8px;}
.kpi-grid-6 .kpi-val{font-size:1.28rem;}
.kpi-grid-6 .kpi-hint{font-size:10px;line-height:1.3;margin-top:6px;}
.kpi-grid-6 .kpi-head{margin-bottom:6px;min-height:20px;}
.kpi-grid-6 .kpi-icon{font-size:.9rem;}
.kpi-grid-duo > .kpi-card{grid-column:span 2;}
@media (max-width:1180px){.kpi-grid-duo > .kpi-card{grid-column:span 1;}}
.kpi-card{
 position:relative;background:linear-gradient(165deg,#111b12 0%,var(--sigcf-card) 55%);
 border:1px solid var(--sigcf-border);border-radius:12px;padding:14px 16px 12px;
 box-shadow:var(--sigcf-shadow-sm);min-width:0;overflow:hidden;
 transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease;}
.kpi-card:hover{
 transform:translateY(-1px);
 border-color:rgba(111,207,96,.22);
 box-shadow:0 8px 22px rgba(0,0,0,.28);}
.kpi-head{display:flex;align-items:center;gap:8px;margin:0 0 8px;min-height:22px;}
.kpi-dot{
 width:6px;height:6px;border-radius:50%;flex-shrink:0;
 background:var(--sigcf-green);opacity:.7;box-shadow:0 0 0 3px rgba(111,207,96,.12);}
.kpi-tone-clima .kpi-dot{background:#7a9aae;box-shadow:0 0 0 3px rgba(122,154,174,.15);}
.kpi-tone-mec .kpi-dot{background:#a89078;box-shadow:0 0 0 3px rgba(168,144,120,.12);}
.kpi-tone-motor .kpi-dot{background:#6fcf60;box-shadow:0 0 0 3px rgba(111,207,96,.15);}
.kpi-tone-tec .kpi-dot{background:#a08060;box-shadow:0 0 0 3px rgba(160,128,96,.12);}
.kpi-tone-des .kpi-dot{background:var(--sigcf-ouro);opacity:.85;
 box-shadow:0 0 0 3px rgba(201,162,39,.12);}
.kpi-tone-fuel .kpi-dot{background:var(--sigcf-gold);opacity:.75;
 box-shadow:0 0 0 3px rgba(255,217,102,.1);}
.kpi-tone-mo .kpi-dot{background:#b8a060;box-shadow:0 0 0 3px rgba(184,160,96,.12);}
.kpi-icon{
 font-size:1rem;line-height:1;flex-shrink:0;opacity:.88;}
.kpi-lbl{
 font-size:11px;color:var(--sigcf-label);letter-spacing:.12em;
 text-transform:uppercase;font-weight:600;margin:0;flex:1;line-height:1.25;}
.kpi-val{
 font-size:1.65rem;color:var(--sigcf-gold);font-weight:700;
 font-variant-numeric:tabular-nums;line-height:1.1;margin:0;}
.kpi-hint{font-size:10px;color:var(--sigcf-label);margin:8px 0 0;letter-spacing:.03em;line-height:1.35;
 word-break:break-word;overflow-wrap:anywhere;}
.kpi-lbl{overflow:hidden;text-overflow:ellipsis;}
@media (max-width:1100px){
 .kpi-grid-5,.kpi-grid-4{grid-template-columns:repeat(2,minmax(0,1fr))!important;}}
@media (max-width:520px){
 .kpi-grid-5,.kpi-grid-4{grid-template-columns:1fr!important;}}
.painel-inline-notice{
 font-size:12px;color:var(--sigcf-label);line-height:1.45;margin:0 0 10px;padding:8px 12px;
 border:1px solid var(--sigcf-border);border-radius:10px;background:#101a11;}
.painel-inline-notice strong{color:var(--sigcf-text);font-weight:600;}
.main [data-testid="stAlert"]{margin:0 0 8px!important;padding:0!important;}
.main [data-testid="stAlert"]>div{
 border-radius:10px!important;border:1px solid var(--sigcf-border)!important;
 background:#101a11!important;padding:8px 12px!important;
 box-shadow:none!important;}
.main [data-testid="stAlert"] p,.main [data-testid="stAlert"] [data-testid="stMarkdownContainer"] p{
 color:var(--sigcf-label)!important;font-size:12px!important;line-height:1.45!important;
 letter-spacing:.02em!important;text-transform:none!important;margin:0!important;}
.main [data-testid="stAlert"] strong{color:var(--sigcf-text)!important;font-weight:600!important;}
.main [data-testid="stExpander"]{margin:0 0 10px!important;
 border:1px solid var(--sigcf-border)!important;box-shadow:none!important;}
.main [data-testid="stExpander"] summary{
 font-size:11px!important;letter-spacing:.1em!important;color:var(--sigcf-label)!important;}
.main [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p{
 color:var(--sigcf-label)!important;font-size:12px!important;text-transform:none!important;
 letter-spacing:.02em!important;line-height:1.5!important;}
.comp-wrap{margin:4px 0 10px;}
.sec{margin:4px 0 8px!important;}
.comp-meta{
 display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;
 font-size:11px;color:var(--sigcf-label);letter-spacing:.08em;
 text-transform:uppercase;margin-bottom:8px;}
.comp-bar{display:flex;height:18px;border-radius:9px;overflow:hidden;
 background:#1a2818;border:1px solid var(--sigcf-border);}
.comp-bar span{display:block;height:100%;}
.comp-leg{display:flex;flex-wrap:wrap;gap:14px;margin-top:10px;font-size:11px;
 color:var(--sigcf-text);letter-spacing:.06em;text-transform:uppercase;}
.comp-dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;
 vertical-align:middle;}
.filtros-shell{
 background:rgba(13,22,16,.92);border:1px solid var(--sigcf-border);border-radius:10px;
 padding:6px 10px 6px;margin:0 0 6px;box-shadow:none;}
.filtros-row-host [data-testid="column"]{padding-top:0!important;padding-bottom:0!important;}
.filtros-row-host [data-testid="stVerticalBlock"]{gap:0.2rem!important;}
.filtros-row-host [data-testid="stWidgetLabel"] p{
 font-size:10px!important;margin-bottom:2px!important;}
.filtros-row-host [data-testid="stDateInput"] input,
.filtros-row-host div[data-baseweb="select"] > div{
 background:#121c14!important;color:var(--sigcf-text)!important;
 border:1px solid var(--sigcf-border)!important;border-radius:8px!important;
 min-height:2.15rem!important;font-size:12px!important;}
.filtros-row-host [data-testid="stDateInput"] input:focus,
.filtros-row-host div[data-baseweb="select"] > div:focus-within{
 border-color:rgba(111,207,96,.35)!important;box-shadow:0 0 0 1px rgba(111,207,96,.2)!important;}
.filtros-row-host [data-testid="stMultiSelect"] [data-baseweb="tag"]{
 background:rgba(26,40,24,.95)!important;
 border:1px solid var(--sigcf-border)!important;border-radius:6px!important;}
.filtros-row-host [data-testid="stMultiSelect"] [data-baseweb="tag"] span,
.filtros-row-host [data-testid="stMultiSelect"] [data-baseweb="tag"] > span{
 color:var(--sigcf-text)!important;font-size:11px!important;}
.filtros-row-host [data-testid="stMultiSelect"] div[data-baseweb="select"] > div{
 flex-wrap:wrap!important;max-height:2.35rem!important;overflow:hidden!important;
 align-items:center!important;}
.filtros-row-host [data-testid="stMultiSelect"]:focus-within div[data-baseweb="select"] > div{
 max-height:7.5rem!important;overflow-y:auto!important;}
.filtros-row-host .filtros-btn .stButton > button{
 margin-top:1.15rem!important;min-height:2.15rem!important;width:100%;
 padding:0 10px!important;font-size:11px!important;letter-spacing:.04em;
 white-space:nowrap!important;overflow:visible!important;text-overflow:clip!important;}
.filtros-row-host .filtros-btn [data-testid="stButton"]{min-width:7rem!important;width:100%!important;}
.filtros-row-host [data-testid="column"]:last-child{min-width:108px!important;flex:0 0 auto!important;}
@media (max-width:900px){
 .filtros-row-host .filtros-btn .stButton > button{margin-top:0!important;}}
.main [data-testid="stExpander"]{margin:0 0 6px!important;}
"""
inject_theme(PAINEL_CSS)

st.markdown('<div class="painel-nav-wrap">', unsafe_allow_html=True)
render_navbar(
    logo_html,
    "SIGCF — Painel Operacional de Campo",
    "PWA · leitura",
    logo_width=34,
    compact=True,
)
st.markdown("</div>", unsafe_allow_html=True)

def _cliente():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])


@st.cache_data(ttl=90)
def _medidas_cache(d_ini: str, d_fim: str, frotas: tuple[str, ...], ops: tuple[str, ...]):
    return carregar_medidas(
        _cliente(),
        date.fromisoformat(d_ini),
        date.fromisoformat(d_fim),
        list(frotas) or None,
        list(ops) or None,
    )


@st.cache_data(ttl=90)
def _os_kpi_cache(d_ini: str, d_fim: str, frotas: tuple[str, ...], ops: tuple[str, ...]):
    return carregar_kpi_ordem_servico(
        _cliente(),
        date.fromisoformat(d_ini),
        date.fromisoformat(d_fim),
        list(frotas) or None,
        list(ops) or None,
    )


def _kpi(tone: str, label: str, valor: str, hint: str, icon: str = "") -> str:
    ic = f'<span class="kpi-icon" aria-hidden="true">{icon}</span>' if icon else ""
    return (
        f'<div class="kpi-card kpi-tone-{html.escape(tone)}">'
        f'<div class="kpi-head"><span class="kpi-dot" aria-hidden="true"></span>{ic}'
        f'<div class="kpi-lbl">{html.escape(label)}</div></div>'
        f'<div class="kpi-val">{html.escape(valor)}</div>'
        f'<div class="kpi-hint">{html.escape(hint)}</div></div>'
    )


def _excel(df: pd.DataFrame) -> bytes:
    buf = BytesIO()
    df.to_excel(buf, index=False)
    return buf.getvalue()


def _altair_base(chart):
    return (
        chart.configure_view(strokeWidth=0, fill="transparent")
        .configure_axis(
            labelColor="#e8edd0",
            titleColor="#8aab80",
            gridColor="#2a4030",
            domainColor="#2a4030",
        )
        .configure_legend(
            labelColor="#e8edd0",
            titleColor="#8aab80",
            labelFontSize=12,
            symbolSize=100,
            strokeColor="#2a4030",
            padding=8,
            rowPadding=6,
            columnPadding=20,
        )
    )


tab_pwa, tab_def, tab_adub = st.tabs(["Operacional (PWA)", "Defensivos (PWA)", "Adubação 2026"])

with tab_def:
    try:
        from painel_defensivos import render_defensivos

        render_defensivos(_cliente())
    except Exception as exc:
        st.error(f"Aba defensivos indisponível: {exc}")
    render_footer("SIGCF | Defensivos PWA · vw_api_campo_defensivos_painel")

with tab_adub:
    try:
        from painel_adubacao import render_adubacao

        render_adubacao(_cliente(), _altair_base)
    except Exception as exc:
        st.error(f"Aba adubação indisponível: {exc}")
    render_footer("SIGCF | Adubação florestal 2026 · vw_adubacao_* / planilha controle")

with tab_pwa:
    try:
        dmin, dmax = datas_disponiveis(_cliente())
    except Exception:
        st.error("Sem conexão com o Supabase. Confira internet e o arquivo .streamlit/secrets.toml.")
        st.stop()

    st.markdown('<div class="filtros-shell filtros-row-host">', unsafe_allow_html=True)
    fp, ff, fo, fa = st.columns([1.0, 1.15, 1.15, 0.72], gap="small")
    with fp:
        periodo = st.date_input(
            "Período",
            value=(dmin, dmax),
            min_value=dmin,
            max_value=dmax,
        )

    d_ini, d_fim = normalizar_periodo(periodo, dmin, dmax)
    d_ini_s, d_fim_s = d_ini.isoformat(), d_fim.isoformat()

    _bruto_pre = _medidas_cache(d_ini_s, d_fim_s, tuple(), tuple())
    df_turnos_pre = _bruto_pre.get("turnos")
    if isinstance(df_turnos_pre, pd.DataFrame) and not df_turnos_pre.empty:
        frotas_all = sorted(df_turnos_pre["frota"].dropna().astype(str).unique())
        ops_all = sorted(df_turnos_pre["operador"].dropna().astype(str).unique())
    else:
        frotas_all, ops_all = [], []

    with ff:
        frotas_sel = st.multiselect(
            "Frota",
            frotas_all,
            default=[],
            placeholder="Todas as frotas (vazio = sem filtro)",
            help="Não selecione nada para ver todas; escolha uma ou mais só se quiser restringir.",
        )
    with fo:
        ops_sel = st.multiselect(
            "Operador",
            ops_all,
            default=[],
            placeholder="Todos (vazio = sem filtro)",
        )
    with fa:
        st.markdown('<div class="filtros-btn">', unsafe_allow_html=True)
        recarregar = st.button("Atualizar dados", help="Recarregar dados do Supabase")
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if recarregar:
        st.cache_data.clear()

    med = _medidas_cache(
        d_ini_s,
        d_fim_s,
        tuple(frotas_sel),
        tuple(ops_sel),
    )
    os_k = _os_kpi_cache(
        d_ini_s,
        d_fim_s,
        tuple(frotas_sel),
        tuple(ops_sel),
    )
    k = med["kpis"]

    _fuel_hint = (
        f"C {fmt_br(k['litros_comboio'], 0, ' L')} · P {fmt_br(k['litros_posto'], 0, ' L')}"
    )
    _os_hint = (
        f"{os_k['qtd']} OS emitida(s)"
        if os_k["qtd"]
        else "Nenhuma OS no período (oficina ≥ 09/11)"
    )
    st.markdown(
        '<div class="kpi-grid kpi-grid-5">'
        + _kpi(
            "op",
            "Horas operando (HR)",
            fmt_br(k.get("hora_motor") or k["hora_operada"], 1, " h"),
            f"{k['n_hr_ok']}/{k['n_encerrado']} turnos encerrados",
            "🔩",
        )
        + _kpi(
            "des",
            "Deslocamentos",
            fmt_br(k["h_desloc"], 1, " h"),
            f"{k['n_desloc']} viagem(ns)",
            "🚜",
        )
        + _kpi(
            "mec",
            "Parada mecânica (PWA)",
            fmt_br(k["h_mecanica"], 1, " h"),
            f"{k['n_mecanica']} evento(s) no campo",
            "🔧",
        )
        + _kpi(
            "mec",
            "OS oficina (período)",
            fmt_br(os_k["horas"], 1, " h") if os_k["qtd"] else "—",
            _os_hint,
            "🛠️",
        )
        + _kpi(
            "tec",
            "Parada técnica",
            fmt_br(k.get("h_tecnica") or 0, 1, " h"),
            f"{k.get('n_tecnica', 0)} evento(s)",
            "📋",
        )
        + "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="kpi-grid kpi-grid-4">'
        + _kpi(
            "fuel",
            "Diesel (período)",
            fmt_br(k["litros_total"], 0, " L"),
            _fuel_hint,
            "⛽",
        )
        + _kpi(
            "fuel",
            "Consumo L/h",
            fmt_br(k["l_por_hora"], 1, " L/h") if k["l_por_hora"] is not None else "—",
            "Litros ÷ horas operando (HR)",
            "📈",
        )
        + _kpi(
            "clima",
            "Parada clima",
            fmt_br(k["h_clima"], 1, " h"),
            f"{k['n_clima']} evento(s)",
            "🌧️",
        )
        + _kpi(
            "mo",
            "Custo MO (HR turno)",
            fmt_moeda(k.get("custo_mo_total"))
            if k.get("custo_mo_total") is not None
            else "—",
            "RH · Controladoria",
            "👷",
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    if k["n_aberto"]:
        st.markdown(
            f'<p class="painel-inline-notice"><strong>{k["n_aberto"]}</strong> turno(s) em aberto '
            "não entram na hora operada do período.</p>",
            unsafe_allow_html=True,
        )

    with st.expander("Escopo do painel · oficina e parada mecânica", expanded=False):
        st.markdown(
            f"**Parada mecânica (PWA):** tempo entre eventos no campo. "
            f"**OS oficina:** leitura de `ordem_servico` (tempo_minutos), desde "
            f"**{OS_OFICINA_DESDE.strftime('%d/%m/%Y')}** — alinhado ao PWA; dias sem torre podem "
            f"ficar só com PWA, sem OS. A conciliação OS × evento ainda não é automática."
        )
        df_os = os_k.get("os")
        if isinstance(df_os, pd.DataFrame) and not df_os.empty:
            tab_os = df_os.copy()
            tab_os["horas"] = tab_os["tempo_minutos"].map(lambda m: fmt_br(m / 60.0, 2))
            tab_os = tab_os.rename(
                columns={
                    "data": "Data",
                    "numero_os": "OS",
                    "id_frota": "Frota",
                    "operador": "Operador",
                    "mecanico": "Mecânico",
                    "tempo_minutos": "Min",
                    "horas": "Horas",
                }
            )
            dark_table(tab_os[["Data", "OS", "Frota", "Operador", "Min", "Horas"]], height=220)

    total_comp = (
        k["h_operada_relogio"] + k["h_almoco"] + k["h_mecanica"] + k["h_clima"] + k["h_desloc"]
    )
    if total_comp > 0:
        segs = [
            ("operada", k["h_operada_relogio"], "#5a9e52", "Operada (relógio)"),
            ("almoco", k["h_almoco"], "#4a5c48", "Almoço"),
            ("mec", k["h_mecanica"], "#8a7a68", "Mecânica"),
            ("clima", k["h_clima"], "#6a8a9e", "Clima"),
            ("des", k["h_desloc"], "#9a8548", "Deslocamento"),
        ]
        barras = "".join(
            f'<span style="width:{(v / total_comp) * 100:.2f}%;background:{cor};" title="{lab}: {fmt_br(v, 1)} h"></span>'
            for _, v, cor, lab in segs
            if v > 0
        )
        leg = "".join(
            f'<span><i class="comp-dot" style="background:{cor}"></i>{html.escape(lab)} {fmt_br(v, 1)} h</span>'
            for _, v, cor, lab in segs
        )
        st.markdown('<div class="sec">Composição da jornada (relógio)</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="comp-wrap"><div class="comp-meta">'
            f"<span>Intervalos classificados {fmt_br(total_comp, 1)} h</span>"
            f"<span>Horímetro {fmt_br(k['hora_operada'], 1)} h</span>"
            f"</div><div class=\"comp-bar\">{barras}</div>"
            f'<div class="comp-leg">{leg}</div></div>',
            unsafe_allow_html=True,
        )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="sec">Horas por tipo</div>', unsafe_allow_html=True)
        df_tipo = pd.DataFrame(
            {
                "tipo": ["Operada (relógio)", "Almoço", "Mecânica", "Deslocamento", "Clima"],
                "horas": [
                    k["h_operada_relogio"],
                    k["h_almoco"],
                    k["h_mecanica"],
                    k["h_desloc"],
                    k["h_clima"],
                ],
            }
        )
        chart_h = (
            alt.Chart(df_tipo)
            .mark_bar(size=36, cornerRadiusEnd=3)
            .encode(
                x=alt.X(
                    "tipo:N",
                    sort=["Operada (relógio)", "Almoço", "Mecânica", "Deslocamento", "Clima"],
                    title=None,
                    axis=alt.Axis(labelAngle=0),
                ),
                y=alt.Y("horas:Q", title="Horas"),
                color=alt.Color(
                    "tipo:N",
                    legend=None,
                    scale=alt.Scale(
                        domain=["Operada (relógio)", "Almoço", "Mecânica", "Deslocamento", "Clima"],
                        range=["#6fcf60", "#5a6b58", "#ff8a65", "#c9a227", "#5eb3ff"],
                    ),
                ),
                tooltip=["tipo", "horas"],
            )
            .properties(height=260)
        )
        st.altair_chart(_altair_base(chart_h), use_container_width=True)

    with c2:
        st.markdown('<div class="sec">Diesel por frota</div>', unsafe_allow_html=True)
        df_f = med["frota"]
        if df_f.empty:
            st.info("Sem abastecimento cruzado neste filtro.")
        else:
            df_fuel = df_f[["frota", "litros_comboio", "litros_posto"]].melt(
                id_vars=["frota"],
                value_vars=["litros_comboio", "litros_posto"],
                var_name="fonte",
                value_name="qtd_litros",
            )
            df_fuel["fonte"] = df_fuel["fonte"].map(
                {"litros_comboio": "Comboio", "litros_posto": "Posto"}
            )
            ordem = df_f.sort_values("litros", ascending=False)["frota"].tolist()
            chart_l = (
                alt.Chart(df_fuel)
                .mark_bar(cornerRadiusEnd=2, stroke="#0a1409", strokeWidth=0.75)
                .encode(
                    x=alt.X(
                        "frota:N",
                        sort=ordem,
                        title=None,
                        axis=alt.Axis(
                            labelAngle=-35,
                            labelAlign="right",
                            labelBaseline="middle",
                            labelPadding=8,
                            labelLimit=96,
                            ticks=False,
                            domain=False,
                            labelFontSize=11,
                        ),
                        scale=alt.Scale(paddingInner=0.28, paddingOuter=0.12),
                    ),
                    y=alt.Y(
                        "qtd_litros:Q",
                        title="Litros",
                        stack="zero",
                        axis=alt.Axis(grid=True, tickCount=5, titlePadding=12),
                    ),
                    color=alt.Color(
                        "fonte:N",
                        scale=alt.Scale(
                            domain=["Comboio", "Posto"],
                            range=[_COLOR_DIESEL_COMBOIO, _COLOR_DIESEL_POSTO],
                        ),
                        legend=alt.Legend(
                            title=None,
                            orient="top",
                            direction="horizontal",
                            offset=4,
                            padding=6,
                            symbolStrokeWidth=0,
                        ),
                    ),
                    tooltip=[
                        alt.Tooltip("frota:N", title="Frota"),
                        alt.Tooltip("fonte:N", title="Fonte"),
                        alt.Tooltip("qtd_litros:Q", title="Litros", format=",.1f"),
                    ],
                )
                .properties(height=280, padding={"top": 16, "left": 8, "right": 8, "bottom": 12})
            )
            st.altair_chart(_altair_base(chart_l), use_container_width=True)

    st.markdown('<div class="sec">Leitura por frota</div>', unsafe_allow_html=True)
    if df_f.empty:
        st.info("Nenhum turno no período.")
    else:
        mostra = df_f[
            [
                "frota",
                "turnos",
                "hora_operada",
                "l_por_hora",
                "litros",
                "litros_comboio",
                "litros_posto",
                "h_clima",
                "h_mecanica",
                "h_desloc",
            ]
        ].copy()
        mostra["hora_operada"] = mostra["hora_operada"].map(lambda v: fmt_br(v, 1))
        mostra["h_clima"] = mostra["h_clima"].map(lambda v: fmt_br(v, 1))
        mostra["h_mecanica"] = mostra["h_mecanica"].map(lambda v: fmt_br(v, 1))
        mostra["h_desloc"] = mostra["h_desloc"].map(lambda v: fmt_br(v, 1))
        mostra["litros_comboio"] = mostra["litros_comboio"].map(lambda v: fmt_br(v, 0))
        mostra["litros_posto"] = mostra["litros_posto"].map(lambda v: fmt_br(v, 0))
        mostra["litros"] = mostra["litros"].map(lambda v: fmt_br(v, 0))
        mostra["l_por_hora"] = mostra["l_por_hora"].map(
            lambda v: fmt_br(v, 1) if v is not None else "—"
        )
        mostra = mostra.rename(
            columns={
                "frota": "Frota",
                "turnos": "Turnos",
                "hora_operada": "Hora operada",
                "l_por_hora": "L/h",
                "litros": "Diesel (L)",
                "litros_comboio": "Comboio (L)",
                "litros_posto": "Posto (L)",
                "h_clima": "Clima",
                "h_mecanica": "Mecânica",
                "h_desloc": "Desloc.",
            }
        )
        dark_table(mostra, height=420)
        st.download_button(
            "Exportar Excel",
            data=_excel(df_f),
            file_name=f"painel_campo_{d_ini}_{d_fim}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    inv = med["invalidos"]
    if not inv.empty:
        st.markdown('<div class="sec">Horímetro fora da hora operada</div>', unsafe_allow_html=True)
        inv_m = inv.copy()
        inv_m["data"] = pd.to_datetime(inv_m["data"], errors="coerce").dt.strftime("%d/%m/%Y")
        for col in ("hori", "horf"):
            inv_m[col] = inv_m[col].apply(
                lambda v: "—" if v is None or (isinstance(v, float) and pd.isna(v)) else v
            )
        inv_m = inv_m.rename(
            columns={
                "id_turno": "ID",
                "data": "Data",
                "frota": "Frota",
                "operador": "Operador",
                "hori": "HORI",
                "horf": "HORF",
                "hr_invalido": "Motivo",
            }
        )
        dark_table(inv_m, height=220)

    fonte = med.get("fonte", "python")
    render_footer(
        "SIGCF | Painel operacional de campo | Núcleo de Controladoria SV · "
        f"fonte: {fonte} (vw_api_campo_* / PostgREST)"
    )
