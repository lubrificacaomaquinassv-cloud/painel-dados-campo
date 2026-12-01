# -*- coding: utf-8 -*-
"""Aba Adubação 2026 — mapa de polígonos + painel lateral (estilo Talhão & Área)."""
from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

try:
    from pwa_medidas import fmt_br, normalizar_periodo
except ImportError:
    fmt_br = lambda v, d=1, suf="": f"{float(v):,.{d}f}{suf}"  # noqa: E731

    def normalizar_periodo(periodo, dmin, dmax):  # noqa: ANN001
        from datetime import date as _date

        if isinstance(periodo, (list, tuple)):
            datas = [d for d in periodo if isinstance(d, _date)]
            if len(datas) >= 2:
                return min(datas[0], datas[1]), max(datas[0], datas[1])
            if len(datas) == 1:
                return datas[0], dmax
        if isinstance(periodo, _date):
            return periodo, periodo
        return dmin, dmax

try:
    import folium
    from streamlit_folium import st_folium

    _MAPA_OK = True
except ImportError:
    _MAPA_OK = False

_ROOT = Path(__file__).resolve().parent
_SECRETS = _ROOT.parent / "requisicao-compras" / ".streamlit" / "secrets.toml"

_COR_APLIC = "#6fcf60"
_COR_PEND = "#2a3228"
_COR_SEM_KML = "#6b5b4f"
_TILE_SAT = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
)
_TILE_ATTR = "Tiles © Esri — Maxar, Earthstar Geographics"

ADUB_CSS = """
.adub-kpi .kpi-val{font-size:1.35rem;}
.adub-filtros-shell{
 background:rgba(13,22,16,.92);border:1px solid var(--sigcf-border);border-radius:10px;
 padding:6px 10px;margin:0 0 8px;}
.adub-filtros-shell [data-testid="column"]{padding-top:0!important;padding-bottom:0!important;}
.adub-filtros-shell [data-testid="stWidgetLabel"] p{font-size:10px!important;margin-bottom:2px!important;}
.adub-filtros-shell [data-testid="stDateInput"] input,
.adub-filtros-shell div[data-baseweb="select"]>div{
 background:#121c14!important;border:1px solid var(--sigcf-border)!important;
 border-radius:8px!important;min-height:2.15rem!important;font-size:12px!important;}
.adub-filtros-shell [data-testid="stMultiSelect"] [data-baseweb="tag"]{
 background:rgba(26,40,24,.95)!important;border:1px solid var(--sigcf-border)!important;border-radius:6px!important;}
.adub-filtros-shell [data-testid="stMultiSelect"] div[data-baseweb="select"]>div{
 max-height:2.35rem!important;overflow:hidden!important;}
.adub-filtros-shell [data-testid="stMultiSelect"]:focus-within div[data-baseweb="select"]>div{
 max-height:7rem!important;overflow-y:auto!important;}
.adub-map-col [data-testid="stFoliumMap"] iframe,
.adub-map-col [data-testid="stIFrame"] iframe{
 border:1px solid rgba(201,162,39,.35)!important;border-radius:12px!important;
 box-shadow:0 12px 32px rgba(0,0,0,.45)!important;min-height:640px!important;}
.adub-map-toolbar{
 display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;
 margin:4px 0 6px;}
.adub-map-toolbar .adub-map-hint{font-size:11px;color:var(--sigcf-label);line-height:1.35;max-width:72%;}
.adub-map-leg{
 display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:8px 0 0;
 padding:8px 12px;border:1px solid var(--sigcf-border);border-radius:10px;background:#101a11;}
.adub-map-leg span{font-size:10px;color:var(--sigcf-label);letter-spacing:.08em;text-transform:uppercase;}
.adub-scale{display:flex;height:12px;border-radius:6px;overflow:hidden;flex:1;min-width:160px;max-width:320px;
 border:1px solid rgba(201,162,39,.2);}
.adub-scale i{display:block;flex:1;height:100%;}
.adub-scale-meta{font-size:10px;color:var(--sigcf-gold);letter-spacing:.04em;white-space:nowrap;}
.adub-side{
 background:linear-gradient(165deg,#0e1610 0%,#121c14 100%);
 border:1px solid var(--sigcf-border);border-radius:12px;
 padding:12px 14px;max-height:640px;overflow-y:auto;
 box-shadow:0 8px 24px rgba(0,0,0,.25);}
.adub-side-host [data-testid="stSelectbox"] div[data-baseweb="select"]>div{
 background:#121c14!important;border:1px solid rgba(201,162,39,.28)!important;
 border-radius:8px!important;min-height:2.4rem!important;}
.adub-side h4{margin:0 0 6px;font-size:13px;color:var(--sigcf-gold);letter-spacing:.06em;}
.adub-meta{font-size:12px;color:var(--sigcf-label);line-height:1.55;margin:0 0 12px;
 padding-bottom:10px;border-bottom:1px solid var(--sigcf-border);}
.adub-meta b{color:var(--sigcf-text);}
.adub-cards{display:flex;flex-direction:column;gap:8px;}
.adub-card{
 background:linear-gradient(165deg,#0e1610,#121c14);border:1px solid var(--sigcf-border);
 border-radius:10px;padding:10px 12px;border-left:3px solid var(--sigcf-green);}
.adub-card-tipo{font-size:10px;color:var(--sigcf-label);letter-spacing:.1em;text-transform:uppercase;margin:0 0 4px;}
.adub-card-data{font-size:13px;color:var(--sigcf-gold);font-weight:700;margin:0 0 6px;}
.adub-card-insumo{font-size:12px;color:var(--sigcf-text);font-weight:600;margin:0 0 6px;line-height:1.35;}
.adub-card-grid{display:grid;grid-template-columns:1fr 1fr;gap:4px 10px;font-size:11px;color:var(--sigcf-label);}
.adub-card-grid span b{color:var(--sigcf-text);font-weight:600;}
.adub-leg{font-size:11px;color:var(--sigcf-label);display:flex;gap:14px;flex-wrap:wrap;margin:12px 0 0;}
.adub-dot{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:middle;
 border:1px solid rgba(255,255,255,.15);}
.adub-warn-soft{
 font-size:11px;color:#c9a227;line-height:1.4;margin:10px 0 0;padding:8px 10px;
 border:1px solid rgba(201,162,39,.25);border-radius:8px;background:rgba(40,32,12,.35);}
"""


def _pg_conn():
    import psycopg2

    cfg = None
    try:
        if hasattr(st, "secrets") and "connections" in st.secrets:
            cfg = dict(st.secrets["connections"]["supabase"])
    except Exception:
        cfg = None
    if not cfg and _SECRETS.is_file():
        import tomllib

        cfg = dict(tomllib.load(open(_SECRETS, "rb"))["connections"]["supabase"])
    if not cfg:
        raise RuntimeError(
            "Sem conexão Postgres. No Streamlit Cloud use a view vw_adubacao_mapa_geojson "
            "(API Supabase) ou adicione [connections.supabase] nos Secrets."
        )
    return psycopg2.connect(
        host=cfg["host"],
        port=int(cfg.get("port") or 5432),
        database=cfg["database"],
        user=cfg["username"],
        password=cfg["password"],
        sslmode=str(cfg.get("sslmode") or "require"),
    )


@st.cache_data(ttl=120)
def carregar_adubacao(_client, d_ini: str, d_fim: str) -> dict:
    q_apps = (
        _client.table("vw_adubacao_aplicacoes_painel")
        .select("*")
        .gte("data", d_ini)
        .lte("data", d_fim)
        .order("data", desc=True)
        .limit(2000)
        .execute()
    )
    q_mapa = (
        _client.table("vw_adubacao_mapa_ponto")
        .select("*")
        .eq("ano", 2026)
        .limit(500)
        .execute()
    )
    apps = pd.DataFrame(q_apps.data or [])
    mapa = pd.DataFrame(q_mapa.data or [])
    if not apps.empty and "data" in apps.columns:
        apps["data"] = pd.to_datetime(apps["data"], errors="coerce")
    return {"apps": apps, "mapa": mapa}


def _normaliza_poligonos_df(rows: list) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame()
    out = []
    for r in rows:
        row = dict(r)
        gj = row.get("geojson")
        if gj is not None and not isinstance(gj, str):
            row["geojson"] = json.dumps(gj, ensure_ascii=False)
        out.append(row)
    return pd.DataFrame(out)


@st.cache_data(ttl=300)
def carregar_poligonos(_client, _rev: str = "v2") -> pd.DataFrame:
    """Polígonos: API Supabase (Cloud) → fallback Postgres direto."""
    cols = (
        "talhao_codigo,talhao_label,projeto_carga,status_mapa,"
        "n_aplicacoes_2026,ultima_data,kg_total_sum,area_floresta_ha,geojson"
    )
    if _client is not None:
        try:
            q = (
                _client.table("vw_adubacao_mapa_geojson")
                .select(cols)
                .eq("ano", 2026)
                .limit(500)
                .execute()
            )
            df = _normaliza_poligonos_df(q.data or [])
            if not df.empty:
                return df
        except Exception as ex:
            st.session_state["adub_poli_api_err"] = str(ex)

    import psycopg2.extras

    sql = """
    SELECT talhao_codigo, talhao_label, projeto_carga, status_mapa,
           n_aplicacoes_2026, ultima_data, kg_total_sum, area_floresta_ha,
           geojson::text AS geojson
    FROM public.vw_adubacao_mapa_geojson
    """
    try:
        with _pg_conn() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(sql)
                rows = cur.fetchall()
        return pd.DataFrame(rows)
    except Exception as ex:
        st.session_state["adub_poli_pg_err"] = str(ex)
        return pd.DataFrame()


def _cor_status(status: str) -> str:
    if status == "com_aplicacao":
        return _COR_APLIC
    return _COR_PEND


def _kg_por_talhao(apps: pd.DataFrame) -> dict[str, float]:
    if apps.empty or "talhao_codigo" not in apps.columns:
        return {}
    col = "kg_total"
    if col not in apps.columns:
        return {}
    g = apps.groupby(apps["talhao_codigo"].astype(str), dropna=True)[col].sum()
    return {str(k): float(v) for k, v in g.items() if pd.notna(v)}


def _cor_intensidade(kg: float, kg_min: float, kg_max: float) -> str:
    """Escala verde → amarelo → vermelho (estilo painel operacional / referência Lovable)."""
    if kg_max <= kg_min:
        t = 0.55
    else:
        t = (kg - kg_min) / (kg_max - kg_min)
    t = max(0.0, min(1.0, t))
    if t < 0.34:
        return "#2d5a3a"
    if t < 0.62:
        return "#5a9e4d"
    if t < 0.82:
        return "#d4b83d"
    return "#d96b4a"


def _estilo_poligono(
    status: str,
    selecionado: bool,
    kg: float,
    kg_min: float,
    kg_max: float,
) -> dict:
    if selecionado:
        fill = _cor_intensidade(kg, kg_min, kg_max) if status == "com_aplicacao" else "#4a6048"
        return {
            "fillColor": fill,
            "color": "#fff8dc",
            "weight": 3.5,
            "fillOpacity": 0.78,
        }
    if status == "com_aplicacao":
        fill = _cor_intensidade(kg, kg_min, kg_max)
        return {
            "fillColor": fill,
            "color": "#f5dc4a",
            "weight": 2.2,
            "fillOpacity": 0.62,
        }
    return {
        "fillColor": "#1a221c",
        "color": "#9a8a72",
        "weight": 1.6,
        "fillOpacity": 0.55,
        "dashArray": "4 3",
    }


def _anel_poligono(geojson_text: str) -> list[list[list[float]]]:
    try:
        gj = json.loads(geojson_text) if isinstance(geojson_text, str) else geojson_text
    except (json.JSONDecodeError, TypeError):
        return []
    if not isinstance(gj, dict):
        return []
    tipo = gj.get("type")
    if tipo == "Polygon":
        return [gj["coordinates"][0]]
    if tipo == "MultiPolygon":
        return [p[0] for p in gj.get("coordinates", []) if p]
    return []


def _ponto_no_anel(lng: float, lat: float, anel: list) -> bool:
    inside = False
    n = len(anel)
    if n < 3:
        return False
    j = n - 1
    for i in range(n):
        xi, yi = float(anel[i][0]), float(anel[i][1])
        xj, yj = float(anel[j][0]), float(anel[j][1])
        if ((yi > lat) != (yj > lat)) and (
            lng < (xj - xi) * (lat - yi) / (yj - yi + 1e-15) + xi
        ):
            inside = not inside
        j = i
    return inside


def _talhao_no_clique(lat: float, lng: float, poli: pd.DataFrame) -> str | None:
    for _, row in poli.iterrows():
        cod = str(row.get("talhao_codigo") or "")
        for anel in _anel_poligono(row.get("geojson") or ""):
            if _ponto_no_anel(lng, lat, anel):
                return cod
    return None


def _apps_por_talhao(apps: pd.DataFrame) -> dict[str, pd.DataFrame]:
    if apps.empty or "talhao_codigo" not in apps.columns:
        return {}
    out: dict[str, pd.DataFrame] = {}
    for cod, grp in apps.groupby(apps["talhao_codigo"].astype(str)):
        out[str(cod)] = grp.sort_values("data", ascending=False)
    return out


def _tooltip_curto(cod: str, row: pd.Series, kg: float) -> str:
    proj = html.escape(str(row.get("projeto_carga") or "—")[:48])
    kg_s = f"{float(kg):,.0f} kg".replace(",", ".") if kg > 0 else "Sem kg no período"
    return f"<b>Talhão {html.escape(cod)}</b><br>{proj}<br><span style='color:#d4b83d'>{kg_s}</span>"


def _label_div(cod: str, kg: float, selecionado: bool, destaque: bool) -> str:
    if selecionado:
        kg_ln = f"<span style='font-size:8px;opacity:.92'>{kg:,.0f} kg</span>".replace(",", ".") if kg else ""
        return (
            f"<div style='text-align:center;min-width:2.5em;padding:3px 6px;"
            f"border:2px solid #fff8dc;border-radius:8px;background:rgba(8,14,10,.72);"
            f"font-size:11px;color:#fff8dc;font-weight:800;line-height:1.2;"
            f"text-shadow:0 0 6px #000;box-shadow:0 0 12px rgba(212,184,61,.45);'>"
            f"{html.escape(cod)}{kg_ln}</div>"
        )
    if destaque:
        return (
            f"<div style='font-size:9px;color:#f0e6c8;font-weight:700;"
            f"text-shadow:0 0 4px #000,0 0 2px #000;letter-spacing:.02em'>"
            f"{html.escape(cod)}</div>"
        )
    return ""


def _tooltip_html(cod: str, row: pd.Series, apps_grp: pd.DataFrame | None) -> str:
    proj = row.get("projeto_carga") or ""
    lines = [f"<b>Talhão {cod}</b>", proj, ""]
    if apps_grp is not None and not apps_grp.empty:
        for _, ap in apps_grp.head(3).iterrows():
            dt = pd.to_datetime(ap.get("data"), errors="coerce")
            ds = dt.strftime("%d/%m/%Y") if pd.notna(dt) else "—"
            fert = ap.get("fertilizante") or "—"
            op = ap.get("operador") or "—"
            kg = ap.get("kg_total")
            dose = ap.get("dose_realizada_ha")
            tipo = ap.get("tipo_aplicacao") or ""
            lines.append(f"<b>{ds}</b> · {tipo}")
            lines.append(f"{fert}")
            lines.append(f"Operador: {op}")
            if kg is not None and pd.notna(kg):
                lines.append(f"{float(kg):,.0f} kg" + (f" ({float(dose):,.0f} kg/ha)" if pd.notna(dose) else ""))
            lines.append("")
    else:
        lines.append("<i>Sem aplicação no período filtrado</i>")
    return "<br>".join(lines)


def _card_aplicacao_html(ap: pd.Series) -> str:
    dt = pd.to_datetime(ap.get("data"), errors="coerce")
    ds = dt.strftime("%d/%m/%Y") if pd.notna(dt) else "—"
    tipo = html.escape(str(ap.get("tipo_aplicacao") or "Aplicação"))
    fert = html.escape(str(ap.get("fertilizante") or "—"))
    op = html.escape(str(ap.get("operador") or "—"))
    kg = ap.get("kg_total")
    dose = ap.get("dose_realizada_ha")
    prev = ap.get("dose_recomendada_ha")
    kg_s = f"{float(kg):,.0f} kg".replace(",", ".") if pd.notna(kg) else "—"
    dose_s = f"{float(dose):,.1f} kg/ha".replace(",", ".") if pd.notna(dose) else "—"
    prev_s = f"{float(prev):,.0f} kg/ha".replace(",", ".") if pd.notna(prev) else "—"
    return (
        f'<div class="adub-card">'
        f'<p class="adub-card-tipo">{tipo}</p>'
        f'<p class="adub-card-data">{ds}</p>'
        f'<p class="adub-card-insumo">{fert}</p>'
        f'<div class="adub-card-grid">'
        f"<span><b>Operador</b><br>{op}</span>"
        f"<span><b>Quantidade</b><br>{kg_s}</span>"
        f"<span><b>Dose realizada</b><br>{dose_s}</span>"
        f"<span><b>Previsto</b><br>{prev_s}</span>"
        f"</div></div>"
    )


def _folium_mapa(
    df: pd.DataFrame,
    apps: pd.DataFrame,
    sel_cod: str | None = None,
) -> tuple[folium.Map, dict] | None:
    if df.empty:
        return None
    por_tal = _apps_por_talhao(apps)
    kg_map = _kg_por_talhao(apps)
    vals = [v for v in kg_map.values() if v > 0]
    kg_min = min(vals) if vals else 0.0
    kg_max = max(vals) if vals else 0.0
    destaques = set(
        c for c, _ in sorted(kg_map.items(), key=lambda x: x[1], reverse=True)[:14] if _ > 0
    )

    m = folium.Map(
        tiles=_TILE_SAT,
        attr=_TILE_ATTR,
        zoom_control=True,
        location=[-22.05, -50.55],
        zoom_start=12,
        control_scale=True,
        prefer_canvas=True,
        min_zoom=10,
        max_zoom=17,
    )

    for _, row in df.iterrows():
        try:
            gj = json.loads(row["geojson"]) if isinstance(row["geojson"], str) else row["geojson"]
        except (json.JSONDecodeError, TypeError):
            continue
        cod = str(row.get("talhao_codigo") or "?")
        selecionado = bool(sel_cod and cod == str(sel_cod))
        status = str(row.get("status_mapa") or "")
        kg = float(kg_map.get(cod, 0.0))
        estilo = _estilo_poligono(status, selecionado, kg, kg_min, kg_max)
        folium.GeoJson(
            gj,
            style_function=lambda _x, e=estilo: dict(e),
            tooltip=folium.Tooltip(_tooltip_curto(cod, row, kg), sticky=False),
            popup=folium.Popup(
                _tooltip_html(cod, row, por_tal.get(str(cod))),
                max_width=320,
            ),
        ).add_to(m)
        if isinstance(gj, dict) and gj.get("type") in ("Polygon", "MultiPolygon"):
            lat, lng = None, None
            if gj.get("type") == "Polygon":
                coords = gj["coordinates"][0]
                if coords:
                    lat = sum(p[1] for p in coords) / len(coords)
                    lng = sum(p[0] for p in coords) / len(coords)
            elif gj.get("coordinates"):
                pts = gj["coordinates"][0][0]
                if pts:
                    lat = sum(p[1] for p in pts) / len(pts)
                    lng = sum(p[0] for p in pts) / len(pts)
            if lat is not None and lng is not None:
                sel = bool(sel_cod and cod == str(sel_cod))
                lbl = _label_div(cod, kg, sel, cod in destaques)
                if lbl:
                    folium.Marker(
                        [lat, lng],
                        icon=folium.DivIcon(
                            html=lbl,
                            icon_size=(48, 28) if sel else (36, 14),
                            icon_anchor=(24, 14) if sel else (18, 7),
                        ),
                    ).add_to(m)
    try:
        b = m.get_bounds()
        if b and len(b) == 2:
            m.fit_bounds(b, padding=(32, 32))
    except (ValueError, TypeError):
        pass
    meta = {"kg_min": kg_min, "kg_max": kg_max, "n_destaques": len(destaques)}
    return m, meta


def _detalhe_talhao(apps: pd.DataFrame, cod: str) -> pd.DataFrame:
    if apps.empty or not cod:
        return pd.DataFrame()
    col = "talhao_codigo" if "talhao_codigo" in apps.columns else "talhao"
    sub = apps[apps[col].astype(str) == str(cod)].copy()
    if "data" in sub.columns:
        sub = sub.sort_values("data", ascending=False)
    return sub


def render_adubacao(client, altair_base=None) -> None:
    st.markdown(f"<style>{ADUB_CSS}</style>", unsafe_allow_html=True)

    st.markdown(
        '<p class="painel-inline-notice">'
        "<strong>Mapa da fazenda — adubação 2026</strong> · satélite Esri · cor do talhão pela "
        "quantidade aplicada no período · clique no polígono ou escolha o talhão à direita."
        "</p>",
        unsafe_allow_html=True,
    )

    d0, d1 = date(2026, 1, 1), date(2026, 12, 31)
    st.markdown('<div class="adub-filtros-shell">', unsafe_allow_html=True)
    r1, r2, r3, r4 = st.columns([1.05, 1.15, 1.05, 0.42])
    with r1:
        periodo = st.date_input("Período aplicação", value=(d0, d1), min_value=d0, max_value=d1)
    d_ini, d_fim = normalizar_periodo(periodo, d0, d1)

    dados = carregar_adubacao(client, d_ini.isoformat(), d_fim.isoformat())
    apps, mapa = dados["apps"], dados["mapa"]
    poli = carregar_poligonos(client)

    projetos = sorted(mapa["projeto_carga"].dropna().unique()) if not mapa.empty else []
    tipos = sorted(apps["tipo_aplicacao"].dropna().unique()) if not apps.empty else []

    with r2:
        proj_sel = st.multiselect(
            "Projeto",
            projetos,
            default=[],
            placeholder="Todos os projetos",
            help="Deixe vazio para ver todos.",
        )
    with r3:
        tipo_sel = st.multiselect(
            "Tipo adubação",
            tipos,
            default=[],
            placeholder="Todos os tipos",
            help="Deixe vazio para ver todos.",
        )
    with r4:
        if st.button("Atualizar", use_container_width=True, help="Recarregar dados"):
            st.cache_data.clear()
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    if proj_sel and not mapa.empty:
        mapa = mapa[mapa["projeto_carga"].isin(proj_sel)]
        if not poli.empty:
            poli = poli[poli["projeto_carga"].isin(proj_sel)]
    if not apps.empty:
        if proj_sel:
            apps = apps[apps["projeto_carga"].isin(proj_sel)]
        if tipo_sel and "tipo_aplicacao" in apps.columns:
            apps = apps[apps["tipo_aplicacao"].isin(tipo_sel)]

    # status no período (não só ano inteiro)
    if not mapa.empty and not apps.empty:
        cod_com = set(apps["talhao_codigo"].dropna().astype(str))
        mapa = mapa.copy()
        mapa["status_mapa"] = mapa.apply(
            lambda r: "com_aplicacao"
            if str(r["talhao_codigo"]) in cod_com
            else ("sem_poligono" if r.get("status_mapa") == "sem_poligono" else "sem_aplicacao"),
            axis=1,
        )
        if not poli.empty:
            poli = poli.merge(
                mapa[["talhao_codigo", "status_mapa"]],
                on="talhao_codigo",
                how="left",
                suffixes=("", "_m"),
            )
            poli["status_mapa"] = poli["status_mapa_m"].fillna(poli["status_mapa"])
            poli.drop(columns=[c for c in poli.columns if c.endswith("_m")], inplace=True, errors="ignore")

    n_cad = len(mapa)
    n_geom = int((mapa["status_mapa"] != "sem_poligono").sum()) if not mapa.empty else 0
    n_aplic = int((apps["talhao_codigo"].nunique()) if not apps.empty else 0)
    kg = float(apps["kg_total"].sum()) if not apps.empty and "kg_total" in apps.columns else 0.0

    st.markdown(
        '<div class="kpi-grid kpi-grid-4 adub-kpi">'
        f'<div class="kpi-card"><div class="kpi-lbl">Talhões cadastro</div>'
        f'<div class="kpi-val">{n_cad}</div></div>'
        f'<div class="kpi-card kpi-tone-motor"><div class="kpi-lbl">Com aplicação no período</div>'
        f'<div class="kpi-val">{n_aplic}</div></div>'
        f'<div class="kpi-card kpi-tone-des"><div class="kpi-lbl">Kg aplicados</div>'
        f'<div class="kpi-val">{fmt_br(kg, 0, "")}</div></div>'
        f'<div class="kpi-card kpi-tone-mec"><div class="kpi-lbl">Sem polígono KML</div>'
        f'<div class="kpi-val">{n_cad - n_geom}</div></div>'
        "</div>",
        unsafe_allow_html=True,
    )

    col_map, col_side = st.columns([1.78, 1], gap="medium")

    opcoes = (
        sorted(mapa["talhao_codigo"].dropna().astype(str).unique()) if not mapa.empty else []
    )
    labels = {}
    if not mapa.empty:
        for _, r in mapa.iterrows():
            c = str(r["talhao_codigo"])
            n = int(r.get("n_aplicacoes_2026") or 0)
            labels[c] = f"{c} — {r.get('projeto_carga') or ''} ({n} aplicações no ano)"

    # Talhões com lançamento no período primeiro no combo
    com_app = sorted(apps["talhao_codigo"].dropna().astype(str).unique()) if not apps.empty else []
    opcoes_ord = com_app + [c for c in opcoes if c not in com_app]

    if "adub_talhao_sel" not in st.session_state:
        st.session_state.adub_talhao_sel = opcoes_ord[0] if opcoes_ord else ""
    if opcoes_ord and st.session_state.adub_talhao_sel not in opcoes_ord:
        st.session_state.adub_talhao_sel = opcoes_ord[0]

    sel_atual = str(st.session_state.adub_talhao_sel or "")

    with col_map:
        st.markdown('<div class="adub-map-col">', unsafe_allow_html=True)
        st.markdown('<div class="sec">Mapa da fazenda</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="adub-map-toolbar">'
            "<span class='adub-map-hint'>Satélite Esri · intensidade = kg no período filtrado · "
            "clique no polígono ou use o painel à direita · rótulos: talhão selecionado e maiores saídas.</span>"
            "</div>",
            unsafe_allow_html=True,
        )
        lo_s, hi_s = "0 kg", "—"
        if not _MAPA_OK:
            st.error("Instale: pip install folium streamlit-folium")
        elif poli.empty:
            err = st.session_state.pop("adub_poli_api_err", None) or st.session_state.pop(
                "adub_poli_pg_err", None
            )
            st.warning(
                "Mapa sem polígonos — publique a view **vw_adubacao_mapa_geojson** no Supabase "
                "(script 075) e confira SUPABASE_URL / SUPABASE_KEY no Cloud."
                + (f" Detalhe: {err}" if err else "")
            )
        else:
            built = _folium_mapa(poli, apps, sel_atual)
            if built is None:
                st.warning("Nenhuma geometria para exibir.")
            else:
                m, meta = built
                kg_lo = float(meta.get("kg_min") or 0)
                kg_hi = float(meta.get("kg_max") or 0)
                tb1, tb2 = st.columns([4, 1])
                with tb2:
                    if st.button("Enquadrar fazenda", use_container_width=True, key="adub_fit_map"):
                        st.rerun()
                map_out = st_folium(
                    m,
                    width=None,
                    height=640,
                    use_container_width=True,
                    returned_objects=["last_clicked"],
                    key="adub_folium_map",
                )
                if map_out and map_out.get("last_clicked"):
                    lc = map_out["last_clicked"]
                    cod = _talhao_no_clique(float(lc["lat"]), float(lc["lng"]), poli)
                    if cod and cod != sel_atual:
                        st.session_state.adub_talhao_sel = cod
                        st.rerun()
                lo_s = fmt_br(kg_lo, 0, " kg") if kg_hi > 0 else "0 kg"
                hi_s = fmt_br(kg_hi, 0, " kg") if kg_hi > 0 else "—"
        if not poli.empty and _MAPA_OK:
            st.markdown(
            '<div class="adub-map-leg">'
            f'<span class="adub-scale-meta">{lo_s}</span>'
            '<p style="margin:0 6px 0;font-size:10px;color:var(--sigcf-label)">menor</p>'
            '<div class="adub-scale" aria-hidden="true">'
            '<i style="background:#2d5a3a"></i>'
            '<i style="background:#5a9e4d"></i>'
            '<i style="background:#d4b83d"></i>'
            '<i style="background:#d96b4a"></i>'
            "</div>"
            f'<p style="margin:0 6px 0;font-size:10px;color:var(--sigcf-label)">maior</p>'
            f'<span class="adub-scale-meta">{hi_s}</span>'
            '<span style="margin-left:auto;font-size:10px;color:var(--sigcf-label)">'
            f'<i class="adub-dot" style="background:{_COR_PEND}"></i> sem adubação · tracejado</span>'
            "</div>",
            unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_side:
        st.markdown('<div class="adub-side adub-side-host">', unsafe_allow_html=True)
        st.markdown("<h4>Lançamentos de adubação</h4>", unsafe_allow_html=True)
        st.caption("Dados da planilha / banco: data · insumo · operador · quantidade.")
        st.selectbox(
            "Talhão (lista)",
            options=opcoes_ord if opcoes_ord else [""],
            format_func=lambda x: labels.get(x, x) if x else "—",
            key="adub_talhao_sel",
        )
        sel = st.session_state.adub_talhao_sel
        if sel and not mapa.empty:
            info = mapa[mapa["talhao_codigo"].astype(str) == sel].iloc[0]
            det = _detalhe_talhao(apps, sel)
            st.markdown(
                f'<p class="adub-meta">'
                f"<b>Talhão {sel}</b> · {info.get('projeto_carga', '—')}<br>"
                f"Área floresta: <b>{fmt_br(info.get('area_floresta_ha'), 2, ' ha')}</b> · "
                f"total: <b>{fmt_br(info.get('area_total_ha'), 2, ' ha')}</b><br>"
                f"No período: <b>{len(det)}</b> aplicação(ões) · "
                f"Kg no período: <b>{fmt_br(det['kg_total'].sum(), 0, ' kg') if not det.empty else '0'}</b>"
                f"</p>",
                unsafe_allow_html=True,
            )
            if det.empty:
                st.info("Nenhuma adubação neste talhão no período/tipo filtrados.")
            else:
                cards = "".join(_card_aplicacao_html(det.iloc[i]) for i in range(len(det)))
                st.markdown(f'<div class="adub-cards">{cards}</div>', unsafe_allow_html=True)

        sem = mapa[mapa["status_mapa"] == "sem_poligono"] if not mapa.empty else pd.DataFrame()
        if not sem.empty:
            lista = ", ".join(sem["talhao_codigo"].astype(str).head(8).tolist())
            st.markdown(
                f'<p class="adub-warn-soft"><b>{len(sem)}</b> talhão(ões) sem polígono KML no cadastro'
                f" — ex.: {html.escape(lista)}</p>",
                unsafe_allow_html=True,
            )
        st.markdown(
            '<div class="adub-leg">'
            f'<span><i class="adub-dot" style="background:#5a9e4d"></i>com adubação no período</span>'
            f'<span><i class="adub-dot" style="background:{_COR_PEND}"></i>sem adubação no período</span>'
            "</div>",
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with st.expander("Tabela completa de aplicações (período)", expanded=False):
        if apps.empty:
            st.info("Sem lançamentos.")
        else:
            t = apps.copy()
            if "data" in t.columns:
                t["data"] = pd.to_datetime(t["data"]).dt.strftime("%d/%m/%Y")
            st.dataframe(t, use_container_width=True, height=320)