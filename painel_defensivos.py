# -*- coding: utf-8 -*-
"""Aba Defensivos (PWA) — aplicações por turno/talhão via vw_api_campo_defensivos_painel."""
from __future__ import annotations

import html
from datetime import date
from io import BytesIO

import pandas as pd
import streamlit as st

try:
    from pwa_medidas import datas_disponiveis, fmt_br, normalizar_periodo
except ImportError:
    from datetime import date as _date

    def normalizar_periodo(periodo, dmin, dmax):  # noqa: ANN001
        if isinstance(periodo, (list, tuple)):
            datas = [d for d in periodo if isinstance(d, _date)]
            if len(datas) >= 2:
                return min(datas[0], datas[1]), max(datas[0], datas[1])
            if len(datas) == 1:
                return datas[0], dmax
        if isinstance(periodo, _date):
            return periodo, periodo
        return dmin, dmax

    fmt_br = lambda v, d=1, suf="": f"{float(v):,.{d}f}{suf}".replace(",", "X").replace(".", ",").replace("X", ".")  # noqa: E731

    datas_disponiveis = None

DEF_CSS = """
.def-filtros-shell{
 background:rgba(13,22,16,.92);border:1px solid var(--sigcf-border);border-radius:10px;
 padding:6px 10px;margin:0 0 8px;}
.def-filtros-shell [data-testid="column"]{padding-top:0!important;padding-bottom:0!important;}
"""


@st.cache_data(ttl=90)
def carregar_defensivos(_client, d_ini: str, d_fim: str) -> pd.DataFrame:
    q = (
        _client.table("vw_api_campo_defensivos_painel")
        .select("*")
        .gte("data", d_ini)
        .lte("data", d_fim)
        .order("data", desc=True)
        .limit(3000)
        .execute()
    )
    rows = q.data or []
    df = pd.DataFrame(rows)
  if not df.empty and "data" in df.columns:
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
  return df


def _excel(df: pd.DataFrame) -> bytes:
    buf = BytesIO()
    df.to_excel(buf, index=False)
    return buf.getvalue()


def render_defensivos(client) -> None:
    from sigcf_theme import dark_table

    st.markdown(f"<style>{DEF_CSS}</style>", unsafe_allow_html=True)
    st.markdown(
        '<p class="painel-inline-notice">'
        "<strong>Defensivos e insumos de manejo</strong> — lançamentos do PWA "
        "(<code>campo_aplicacao_insumo</code>) por turno encerrado. Adubos e corretivos de solo ficam na aba Adubação."
        "</p>",
        unsafe_allow_html=True,
    )

    if datas_disponiveis is None:
        dmin, dmax = date(2026, 11, 9), date.today()
    else:
        try:
            dmin, dmax = datas_disponiveis(client)
        except Exception:
            dmin, dmax = date(2026, 11, 9), date.today()

    st.markdown('<div class="def-filtros-shell filtros-row-host">', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([1.05, 1.1, 1.1, 0.5])
    with c1:
        periodo = st.date_input("Período", value=(dmin, dmax), min_value=dmin, max_value=dmax, key="def_periodo")
    d_ini, d_fim = normalizar_periodo(periodo, dmin, dmax)

    try:
        df = carregar_defensivos(client, d_ini.isoformat(), d_fim.isoformat())
    except Exception as ex:
        st.error(
            "View **vw_api_campo_defensivos_painel** ausente ou sem permissão. "
            f"Aplique no Supabase: `sql/133_vw_api_campo_defensivos_painel.sql`. ({ex})"
        )
        st.markdown("</div>", unsafe_allow_html=True)
        return

    frotas = sorted(df["frota"].dropna().astype(str).unique()) if not df.empty else []
    ops = sorted(df["operador"].dropna().astype(str).unique()) if not df.empty else []
    produtos = sorted(df["produto"].dropna().astype(str).unique()) if not df.empty else []

    with c2:
        frota_sel = st.multiselect("Frota", frotas, default=[], placeholder="Todas", key="def_frota")
    with c3:
        op_sel = st.multiselect("Operador", ops, default=[], placeholder="Todos", key="def_op")
    with c4:
        if st.button("Atualizar", use_container_width=True, key="def_reload"):
            st.cache_data.clear()
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    prod_sel = st.multiselect("Produto", produtos, default=[], placeholder="Todos os produtos", key="def_prod")

    if not df.empty:
        if frota_sel:
            df = df[df["frota"].astype(str).isin(frota_sel)]
        if op_sel:
            df = df[df["operador"].astype(str).isin(op_sel)]
        if prod_sel:
            df = df[df["produto"].astype(str).isin(prod_sel)]

    n_lin = len(df)
    n_turn = int(df["id_turno"].nunique()) if n_lin else 0
    n_tal = int(df["talhao_codigo"].dropna().nunique()) if n_lin else 0
    n_prod = int(df["produto"].nunique()) if n_lin else 0
    lt = float(df.loc[df["unidade"] == "LT", "quantidade"].sum()) if n_lin else 0.0
    kg = float(df.loc[df["unidade"] == "KG", "quantidade"].sum()) if n_lin else 0.0

    st.markdown(
        '<div class="kpi-grid kpi-grid-5">'
        f'<div class="kpi-card"><div class="kpi-lbl">Linhas aplicação</div>'
        f'<div class="kpi-val">{n_lin}</div></div>'
        f'<div class="kpi-card kpi-tone-motor"><div class="kpi-lbl">Turnos c/ defensivo</div>'
        f'<div class="kpi-val">{n_turn}</div></div>'
        f'<div class="kpi-card kpi-tone-clima"><div class="kpi-lbl">Talhões</div>'
        f'<div class="kpi-val">{n_tal}</div></div>'
        f'<div class="kpi-card kpi-tone-des"><div class="kpi-lbl">Volume LT</div>'
        f'<div class="kpi-val">{fmt_br(lt, 2)}</div></div>'
        f'<div class="kpi-card kpi-tone-mec"><div class="kpi-lbl">Volume KG</div>'
        f'<div class="kpi-val">{fmt_br(kg, 2)}</div></div>'
        "</div>",
        unsafe_allow_html=True,
    )
    st.caption(f"Produtos distintos no filtro: **{n_prod}**")

    st.markdown('<div class="sec">Aplicações por turno e talhão</div>', unsafe_allow_html=True)
    if df.empty:
        st.info("Nenhum defensivo lançado no período — confira se o operador usou «Lançar insumos» no PWA.")
    else:
        show = df[
            [
                "data",
                "frota",
                "operador",
                "talhao_codigo",
                "produto",
                "quantidade",
                "unidade",
                "id_turno",
                "codigo_sap",
                "observacao",
            ]
        ].copy()
        show["data"] = show["data"].dt.strftime("%d/%m/%Y")
        show["quantidade"] = show["quantidade"].map(lambda v: fmt_br(v, 3))
        show = show.rename(
            columns={
                "data": "Data",
                "frota": "Frota",
                "operador": "Operador",
                "talhao_codigo": "Talhão",
                "produto": "Produto",
                "quantidade": "Qtd",
                "unidade": "Un",
                "id_turno": "Turno",
                "codigo_sap": "SAP",
                "observacao": "Obs",
            }
        )
        dark_table(show, height=480)
        raw = df.copy()
        raw["data"] = pd.to_datetime(raw["data"]).dt.strftime("%Y-%m-%d")
        st.download_button(
            "Exportar Excel",
            data=_excel(raw),
            file_name=f"defensivos_{d_ini}_{d_fim}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="def_xlsx",
        )