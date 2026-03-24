from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from agro_dashboard.analytics import COST_VARIATION_COLUMN, INSIGHT_COMMENT_COLUMN, build_dashboard_bundle, sensitive_factors_frame
from agro_dashboard.config import (
    APP_SUBTITLE,
    APP_TITLE,
    COMMODITY_PROFILES,
    CUSTOM_COMMODITY_NAME,
    DEFAULT_COMMODITY_NAME,
    DEFAULT_REGION_NAME,
    DEFAULT_STATE_CODE,
    get_regions_for_state,
    list_state_codes,
    list_state_names,
)


STATE_NAMES = list_state_names()


def _style() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        :root{--bg:#020617;--panel:rgba(15,23,42,.68);--soft:rgba(255,255,255,.05);--line:rgba(255,255,255,.10);--text:#e2e8f0;--muted:#94a3b8;--green:#34d399;--cyan:#22d3ee;--amber:#f59e0b;--rose:#fb7185;}
        html,body,[class*="css"]{font-family:"Inter",sans-serif}.stApp{background:radial-gradient(circle at 12% 14%, rgba(16,185,129,.16), transparent 22%),radial-gradient(circle at 86% 82%, rgba(34,211,238,.12), transparent 24%),linear-gradient(180deg,#020617 0%,#020817 45%,#02050e 100%);color:var(--text)}
        .block-container{max-width:1380px;padding-top:1rem;padding-bottom:2rem}[data-testid="stSidebar"]{background:rgba(2,6,23,.90);backdrop-filter:blur(20px);border-right:1px solid rgba(255,255,255,.08)}[data-testid="stSidebar"] *{color:var(--text)}
        .glass{position:relative;background:var(--panel);backdrop-filter:blur(24px);border:1px solid var(--line);border-radius:24px;box-shadow:0 8px 32px rgba(2,6,23,.55);overflow:hidden}.glass:before{content:"";position:absolute;top:0;left:0;width:100%;height:1px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.18),transparent)}
        .topbar,.hero,.panel{padding:1.2rem}.topbar{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:1rem;align-items:center;margin-bottom:1rem}.top-title{margin:0;color:#f8fafc;font-size:1.6rem;font-weight:800}.top-copy{margin-top:.25rem;color:var(--muted);font-size:.94rem}
        .top-right{display:flex;align-items:center;gap:.8rem;flex-wrap:wrap}.search{min-width:280px;padding:.78rem 1rem;border-radius:999px;background:var(--soft);border:1px solid rgba(255,255,255,.08);color:var(--muted);font-size:.9rem}.avatar{width:42px;height:42px;border-radius:999px;display:grid;place-items:center;border:1px solid rgba(255,255,255,.10);background:linear-gradient(135deg, rgba(16,185,129,.18), rgba(34,211,238,.18));font-weight:800}
        .hero-grid{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(260px,.85fr);gap:1rem}.eyebrow{display:inline-flex;padding:.36rem .68rem;border-radius:999px;background:rgba(16,185,129,.10);border:1px solid rgba(52,211,153,.18);color:#6ee7b7;font-size:.73rem;text-transform:uppercase;letter-spacing:.12em;font-weight:800;margin-bottom:.9rem}.hero-title{margin:0;color:#f8fafc;font-size:clamp(2rem,3vw,3rem);font-weight:800;line-height:1.03}.hero-copy{margin-top:.9rem;color:var(--muted);line-height:1.7;max-width:58ch}.badge-row{display:flex;gap:.55rem;flex-wrap:wrap;margin-top:1rem}.badge{padding:.45rem .72rem;border-radius:999px;background:var(--soft);border:1px solid rgba(255,255,255,.08);color:#cbd5e1;font-size:.82rem;font-weight:700}
        .hero-side{padding:1rem;border-radius:18px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08)}.side-title{color:#67e8f9;font-size:.78rem;text-transform:uppercase;letter-spacing:.10em;font-weight:800;margin-bottom:.75rem}.side-item{padding:.7rem 0;border-top:1px solid rgba(255,255,255,.07)}.side-item:first-of-type{border-top:0;padding-top:0}.side-label{color:#64748b;font-size:.82rem}.side-value{color:#f8fafc;font-size:.96rem;font-weight:700;line-height:1.45;margin-top:.2rem}
        .kpi-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1rem;margin:1rem 0}.kpi{padding:1.15rem;min-height:182px}.kpi-top{display:flex;justify-content:space-between;align-items:start;gap:1rem;margin-bottom:1rem}.kpi-icon{width:48px;height:48px;border-radius:16px;display:grid;place-items:center;background:var(--soft);border:1px solid rgba(255,255,255,.10);font-weight:800;color:#f8fafc}.kpi-trend{padding:.34rem .55rem;border-radius:999px;font-size:.75rem;font-weight:700;border:1px solid rgba(255,255,255,.08);background:var(--soft)}.kpi-label{color:var(--muted);font-size:.88rem;line-height:1.45}.kpi-val{display:flex;gap:.35rem;align-items:baseline;margin-top:.45rem}.kpi-num{color:#f8fafc;font-size:clamp(1.8rem,2.5vw,2.3rem);font-weight:800;line-height:1}.kpi-unit{color:var(--muted);font-weight:700}
        .panel-head{display:flex;justify-content:space-between;gap:1rem;align-items:start;margin-bottom:1rem}.panel-title{color:#f8fafc;font-size:1.05rem;font-weight:700}.panel-copy{color:var(--muted);font-size:.9rem;line-height:1.55}.chips{display:flex;gap:.5rem;flex-wrap:wrap}.chip{padding:.34rem .72rem;border-radius:999px;background:var(--soft);border:1px solid rgba(255,255,255,.08);color:var(--muted);font-size:.74rem;font-weight:700}.chip.active{color:var(--green);background:rgba(16,185,129,.12);border-color:rgba(52,211,153,.22)}
        .insight,.news,.state,.alert{padding:1rem;border-radius:18px;background:var(--soft);border:1px solid rgba(255,255,255,.06);margin-bottom:.8rem}.insight-title,.alert-title,.state-title{color:#f8fafc;font-size:.9rem;font-weight:700}.insight-value{color:#f8fafc;font-size:1.04rem;font-weight:800;margin:.3rem 0}.insight-copy,.news-copy,.state-copy,.alert-copy{color:var(--muted);font-size:.85rem;line-height:1.55}.news-tag{display:inline-flex;padding:.28rem .55rem;border-radius:999px;background:rgba(34,211,238,.10);color:#67e8f9;font-size:.72rem;font-weight:800;margin-bottom:.5rem}.news-link{color:#f8fafc;text-decoration:none;font-weight:700;line-height:1.45}.news-link:hover{color:#6ee7b7}.news-date,.alert-time{color:#64748b;font-size:.72rem;font-weight:700;margin-top:.55rem}.alert.high{background:linear-gradient(90deg, rgba(251,113,133,.12), rgba(255,255,255,.03));border-left:2px solid var(--rose)}.alert.medium{background:linear-gradient(90deg, rgba(245,158,11,.12), rgba(255,255,255,.03));border-left:2px solid var(--amber)}.alert.low{border-left:2px solid rgba(148,163,184,.35)}
        @media (max-width:1200px){.kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:1100px){.topbar,.hero-grid{grid-template-columns:1fr}}@media (max-width:720px){.kpi-grid{grid-template-columns:1fr}.search{min-width:100%}}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _hero(bundle) -> None:
    st.markdown(
        f"""
        <div class="glass hero">
            <div class="hero-grid">
                <div>
                    <div class="eyebrow">Brasil | multiculturas | mercado agro</div>
                    <div class="hero-title">{APP_TITLE}</div>
                    <div class="hero-copy">Dashboard expandido para suporte nacional, com culturas padrao e modo customizado por ticker. A leitura agora combina mercado, custos, noticias e contexto logistico de {bundle.region_name}.</div>
                    <div class="badge-row"><span class="badge">Cultura: {bundle.commodity_name}</span><span class="badge">UF: {bundle.state_code} - {bundle.state_name}</span><span class="badge">Praca: {bundle.region_name}</span></div>
                </div>
                <div class="hero-side">
                    <div class="side-title">Escopo do radar</div>
                    <div class="side-item"><div class="side-label">Cobertura geografica</div><div class="side-value">Todo o territorio nacional com praca-base por UF</div></div>
                    <div class="side-item"><div class="side-label">Catalogo de culturas</div><div class="side-value">Graos, cafe, pecuaria, fibra, cana e modo customizado</div></div>
                    <div class="side-item"><div class="side-label">Objetivo</div><div class="side-value">Leitura comercial, operacional e logistica para decisao rapida</div></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _kpi(title: str, value: str, unit: str, badge: str, trend: float, positive_color: str) -> None:
    color = positive_color if trend >= 0 else "#fb7185"
    bg = "rgba(16,185,129,.10)" if trend >= 0 else "rgba(251,113,133,.10)"
    st.markdown(f'<div class="glass kpi"><div class="kpi-top"><div class="kpi-icon">{badge}</div><div class="kpi-trend" style="color:{color};background:{bg};">{trend:+.2f}%</div></div><div class="kpi-label">{title}</div><div class="kpi-val"><div class="kpi-num">{value}</div><div class="kpi-unit">{unit}</div></div></div>', unsafe_allow_html=True)


def _price_chart(frame: pd.DataFrame, color: str, title: str) -> go.Figure:
    fig = go.Figure(data=[go.Candlestick(x=frame.index, open=frame["Open"], high=frame["High"], low=frame["Low"], close=frame["Close"], increasing_line_color="#34d399", decreasing_line_color="#fb7185", increasing_fillcolor="#34d399", decreasing_fillcolor="#fb7185", name="Preco")])
    fig.add_trace(go.Scatter(x=frame.index, y=frame["Close"].rolling(20).mean(), mode="lines", line={"color": color, "width": 2.2}, name="MM20"))
    fig.update_layout(title=title, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.02)", font={"color": "#cbd5e1"}, height=430, margin={"l": 8, "r": 8, "t": 48, "b": 8}, xaxis_title="Data", yaxis_title="R$/saca", xaxis_rangeslider_visible=False)
    fig.update_yaxes(gridcolor="rgba(148,163,184,.12)")
    fig.update_xaxes(gridcolor="rgba(148,163,184,.08)")
    return fig


def _cost_chart(frame: pd.DataFrame) -> go.Figure:
    colors = ["#34d399" if value < 0 else "#f59e0b" for value in frame[COST_VARIATION_COLUMN]]
    fig = go.Figure(data=[go.Bar(x=frame["Indicador"], y=frame[COST_VARIATION_COLUMN], marker_color=colors, text=[f"{value:+.2f}%" for value in frame[COST_VARIATION_COLUMN]], textposition="outside")])
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.02)", font={"color": "#cbd5e1"}, height=320, margin={"l": 8, "r": 8, "t": 10, "b": 8}, yaxis_title="Variacao proxy (%)")
    fig.update_yaxes(gridcolor="rgba(148,163,184,.12)")
    return fig


def _alerts(bundle) -> list[dict[str, str]]:
    items = []
    for _, row in bundle.cost_pressure.sort_values(COST_VARIATION_COLUMN, key=lambda s: s.abs(), ascending=False).head(2).iterrows():
        level = "high" if row["Prioridade"] == "Alta" else "medium" if row["Prioridade"] == "Moderada" else "low"
        items.append({"level": level, "title": f"Pressao em {row['Indicador']}", "copy": f"{row['Leitura']} Variacao recente em {row[COST_VARIATION_COLUMN]:+.2f}%.", "time": "Agora"})
    if bundle.news_items:
        news = bundle.news_items[0]
        items.append({"level": "medium", "title": news["title"], "copy": news["summary"], "time": news["published"]})
    return items[:3]


def run_dashboard() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="AG", layout="wide")
    _style()
    with st.sidebar:
        st.markdown("## Radar Nacional")
        st.caption("Escolha a UF, a praca e a cultura desejada. Tambem e possivel operar em modo customizado.")
        states = list_state_codes()
        state_code = st.selectbox("UF", states, index=states.index(DEFAULT_STATE_CODE))
        region_options = get_regions_for_state(state_code)
        default_region = DEFAULT_REGION_NAME if DEFAULT_REGION_NAME in region_options else region_options[0]
        region_name = st.selectbox("Praca", region_options, index=region_options.index(default_region))
        commodity_options = sorted(COMMODITY_PROFILES.keys()) + [CUSTOM_COMMODITY_NAME]
        commodity_name = st.selectbox("Cultura", commodity_options, index=commodity_options.index(DEFAULT_COMMODITY_NAME))
        history_days = st.slider("Janela do grafico", min_value=30, max_value=120, value=90, step=10)
        custom_name = custom_ticker = None
        custom_sack_factor = None
        custom_news_terms = None
        if commodity_name == CUSTOM_COMMODITY_NAME:
            st.markdown("### Cultura customizada")
            custom_name = st.text_input("Nome da cultura", value="Sorgo")
            custom_ticker = st.text_input("Ticker de mercado", value="ZC=F")
            custom_sack_factor = st.number_input("Fator de saca", min_value=1.0, value=25.4, step=0.1)
            custom_news_terms = [term.strip() for term in st.text_input("Termos de noticia", value="sorgo, mercado de sorgo brasil").split(",") if term.strip()]

    st.markdown(f'<div class="glass topbar"><div><div class="top-title">Visao Nacional do Mercado Agro</div><div class="top-copy">{APP_SUBTITLE}</div></div><div class="top-right"><div class="search">Escopo atual: {STATE_NAMES[state_code]} | {region_name}</div><div class="avatar">BR</div></div></div>', unsafe_allow_html=True)

    try:
        with st.spinner("Carregando mercado, custos e noticias do agro brasileiro..."):
            bundle = build_dashboard_bundle(commodity_name=commodity_name, region_name=region_name, custom_name=custom_name, custom_ticker=custom_ticker, custom_sack_factor=custom_sack_factor, custom_news_terms=custom_news_terms)
    except Exception as exc:
        st.error(f"Nao foi possivel montar o dashboard neste momento: {exc}")
        return

    _hero(bundle)
    pressure_signal = float(bundle.cost_pressure[COST_VARIATION_COLUMN].abs().max()) if not bundle.cost_pressure.empty else 0.0
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _kpi(f"{bundle.commodity_name} interno | {bundle.region_name}", f"{bundle.internal_quote.price:,.2f}", "R$/sc", "PI", bundle.internal_quote.day_change_pct, "#34d399")
    with c2:
        _kpi(bundle.futures_quote.label, f"{bundle.futures_quote.price:,.2f}", bundle.futures_quote.currency, "FI", bundle.futures_quote.day_change_pct, "#22d3ee")
    with c3:
        _kpi(bundle.fx_quote.label, f"{bundle.fx_quote.price:,.4f}", "BRL", "FX", bundle.fx_quote.day_change_pct, "#f59e0b")
    with c4:
        _kpi("Pressao operacional", f"{pressure_signal:,.2f}", "%", "OP", pressure_signal, "#34d399")

    left, right = st.columns((1.75, 0.95))
    with left:
        st.markdown('<div class="glass panel">', unsafe_allow_html=True)
        st.markdown(f'<div class="panel-head"><div><div class="panel-title">Preco interno e referencia internacional</div><div class="panel-copy">Candlestick exploratorio com leitura nacional por praca-base, pronto para multiculturas.</div></div><div class="chips"><span class="chip active">{bundle.commodity_name}</span><span class="chip">{bundle.state_code}</span><span class="chip">{history_days} dias</span></div></div>', unsafe_allow_html=True)
        color = COMMODITY_PROFILES[bundle.commodity_name].color if bundle.commodity_name in COMMODITY_PROFILES else "#60a5fa"
        st.plotly_chart(_price_chart(bundle.ohlc_internal.tail(history_days), color, f"{bundle.commodity_name} | preco interno estimado em {bundle.region_name}"), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="glass panel" style="margin-top:1rem;">', unsafe_allow_html=True)
        st.markdown('<div class="panel-head"><div><div class="panel-title">Custos, insumos e logistica</div><div class="panel-copy">Leitura comparativa para frete, adubo, sementes e implementos na praca selecionada.</div></div></div>', unsafe_allow_html=True)
        st.plotly_chart(_cost_chart(bundle.cost_pressure), use_container_width=True)
        st.dataframe(bundle.cost_pressure, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-head"><div><div class="panel-title">Alertas em tempo real</div><div class="panel-copy">Sintese do que mais pode alterar preco, margem e decisao comercial agora.</div></div></div>', unsafe_allow_html=True)
        for item in _alerts(bundle):
            st.markdown(f'<div class="alert {item["level"]}"><div class="alert-title">{item["title"]}</div><div class="alert-copy">{item["copy"]}</div><div class="alert-time">{item["time"]}</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="glass panel" style="margin-top:1rem;">', unsafe_allow_html=True)
        st.markdown('<div class="panel-head"><div><div class="panel-title">Radar estrategico</div><div class="panel-copy">Indicadores condensados para leitura de basis, faixa recente e contexto da praca.</div></div></div>', unsafe_allow_html=True)
        for item in bundle.insight_table.to_dict("records")[:4]:
            st.markdown(f'<div class="insight"><div class="insight-title">{item["Indicador"]}</div><div class="insight-value">{item["Valor"]}</div><div class="insight-copy">{item[INSIGHT_COMMENT_COLUMN]}</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    lower_left, lower_right = st.columns((1.25, 1.0))
    with lower_left:
        st.markdown('<div class="glass panel" style="margin-top:1rem;">', unsafe_allow_html=True)
        st.markdown('<div class="panel-head"><div><div class="panel-title">Noticias e impactos de mercado</div><div class="panel-copy">Feed orientado a cultura e estado para leitura mais util no contexto nacional.</div></div></div>', unsafe_allow_html=True)
        for item in bundle.news_items[:5]:
            title_html = f'<a class="news-link" href="{item["link"]}" target="_blank">{item["title"]}</a>' if item["link"] else f'<span class="news-link">{item["title"]}</span>'
            st.markdown(f'<div class="news"><div class="news-tag">{item["effect"]}</div><div>{title_html}</div><div class="news-copy">{item["summary"]}</div><div class="news-date">{item["published"]}</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with lower_right:
        st.markdown('<div class="glass panel" style="margin-top:1rem;">', unsafe_allow_html=True)
        st.markdown('<div class="panel-head"><div><div class="panel-title">Premissas e fatores sensiveis</div><div class="panel-copy">Base de transparencia para expansao nacional e multiculturas.</div></div></div>', unsafe_allow_html=True)
        for factor in sensitive_factors_frame().to_dict("records")[:3]:
            st.markdown(f'<div class="state"><div class="state-title">{factor["title"]}</div><div class="state-copy">{factor["description"]}</div></div>', unsafe_allow_html=True)
        for assumption in bundle.assumptions[:2]:
            st.markdown(f'<div class="state"><div class="state-title">Premissa operacional</div><div class="state-copy">{assumption}</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
