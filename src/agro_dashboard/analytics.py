from __future__ import annotations

import pandas as pd

from agro_dashboard.config import (
    COMMODITY_PROFILES,
    DEFAULT_COMMODITY_NAME,
    DEFAULT_REGION_NAME,
    MARKET_TICKERS,
    SENSITIVE_FACTORS,
    CommodityProfile,
    RegionProfile,
    build_custom_commodity,
    get_commodity_profile,
    get_region_profile,
    resolve_basis,
)
from agro_dashboard.data_sources import safe_fetch_market_history, safe_fetch_news
from agro_dashboard.models import DashboardBundle, QuoteSnapshot


COST_VARIATION_COLUMN = "Variacao %"
INSIGHT_COMMENT_COLUMN = "Comentario"


def resolve_commodity(
    commodity_name: str,
    custom_name: str | None = None,
    custom_ticker: str | None = None,
    custom_sack_factor: float | None = None,
    custom_news_terms: list[str] | None = None,
) -> CommodityProfile:
    if commodity_name in COMMODITY_PROFILES:
        return get_commodity_profile(commodity_name)
    if custom_name and custom_ticker and custom_sack_factor:
        return build_custom_commodity(custom_name, custom_ticker, custom_sack_factor, custom_news_terms)
    raise ValueError("commodity_name invalido. Informe uma cultura do catalogo ou configure uma cultura customizada.")


def resolve_region(region_name: str) -> RegionProfile:
    return get_region_profile(region_name or DEFAULT_REGION_NAME)


def compute_quote_snapshot(history: pd.DataFrame, symbol: str, label: str, currency: str, source: str) -> QuoteSnapshot:
    close = history["Close"].dropna()
    current_price = float(close.iloc[-1])
    previous = float(close.iloc[-2]) if len(close) > 1 else current_price
    week_anchor = float(close.iloc[-6]) if len(close) > 5 else previous
    day_change = ((current_price / previous) - 1.0) * 100 if previous else 0.0
    week_change = ((current_price / week_anchor) - 1.0) * 100 if week_anchor else 0.0
    return QuoteSnapshot(symbol, label, current_price, day_change, week_change, currency, source)


def futures_to_brl_per_sack(futures_history: pd.DataFrame, fx_history: pd.DataFrame, sack_factor: float, basis_brl_saca: float) -> pd.DataFrame:
    aligned_fx = fx_history.reindex(futures_history.index).ffill().bfill()
    internal = futures_history.copy()
    for column in ["Open", "High", "Low", "Close"]:
        internal[column] = (futures_history[column] * aligned_fx["Close"] / sack_factor) + basis_brl_saca
    return internal.dropna()


def _change_pct(history: pd.DataFrame) -> float:
    close = history["Close"].dropna()
    if len(close) < 2:
        return 0.0
    return ((float(close.iloc[-1]) / float(close.iloc[0])) - 1.0) * 100


def build_cost_pressure(region: RegionProfile) -> pd.DataFrame:
    brent_hist = safe_fetch_market_history(MARKET_TICKERS["brent"], period="1mo")
    natgas_hist = safe_fetch_market_history(MARKET_TICKERS["natgas"], period="1mo")
    seeds_hist = safe_fetch_market_history(MARKET_TICKERS["seeds"], period="1mo")
    implements_hist = safe_fetch_market_history(MARKET_TICKERS["implements"], period="1mo")
    fertilizer_hist = safe_fetch_market_history(MARKET_TICKERS["fertilizer"], period="1mo")
    rows = [
        {"Indicador": "Frete", "Proxy": "Brent + fator regional", COST_VARIATION_COLUMN: _change_pct(brent_hist) * region.freight_index, "Leitura": "Pressao no transporte e no preco liquido na origem."},
        {"Indicador": "Adubo", "Proxy": "Mosaic + gas natural", COST_VARIATION_COLUMN: ((_change_pct(fertilizer_hist) * 0.65) + (_change_pct(natgas_hist) * 0.35)) * region.fertilizer_index, "Leitura": "Sinaliza pressao de custo para implantacao e cobertura."},
        {"Indicador": "Implementos", "Proxy": "Deere + fator regional", COST_VARIATION_COLUMN: _change_pct(implements_hist) * region.implement_index, "Leitura": "Reflete tendencia de maquinas, pecas e manutencao."},
        {"Indicador": "Sementes", "Proxy": "Corteva + fator regional", COST_VARIATION_COLUMN: _change_pct(seeds_hist) * region.seed_index, "Leitura": "Ajuda a visualizar pressao em tecnologia e material genetico."},
    ]
    frame = pd.DataFrame(rows)
    frame["Prioridade"] = frame[COST_VARIATION_COLUMN].apply(lambda value: "Alta" if abs(value) >= 4 else "Moderada" if abs(value) >= 2 else "Baixa")
    return frame


def build_news_queries(commodity: CommodityProfile, region: RegionProfile) -> tuple[str, ...]:
    base = [f"agronegocio {commodity.name} {region.state_name}", f"frete agricola {region.state_name}", f"clima safra {commodity.name} brasil"]
    base.extend(commodity.news_terms[:2])
    return tuple(dict.fromkeys(query for query in base if query))


def build_insight_table(commodity: CommodityProfile, region: RegionProfile, internal_history: pd.DataFrame, futures_quote: QuoteSnapshot, fx_quote: QuoteSnapshot, basis_brl_saca: float) -> pd.DataFrame:
    rolling_mean = float(internal_history["Close"].tail(20).mean())
    recent_high = float(internal_history["High"].tail(20).max())
    recent_low = float(internal_history["Low"].tail(20).min())
    rows = [
        {"Indicador": "Preco interno estimado", "Valor": f"R$ {internal_history['Close'].iloc[-1]:,.2f}/sc", INSIGHT_COMMENT_COLUMN: "Preco direcional da praca para leitura comercial e de hedge."},
        {"Indicador": "Media movel 20 dias", "Valor": f"R$ {rolling_mean:,.2f}/sc", INSIGHT_COMMENT_COLUMN: "Base para avaliar aceleracao, consolidacao ou exaustao."},
        {"Indicador": "Faixa recente 20 dias", "Valor": f"R$ {recent_low:,.2f} a R$ {recent_high:,.2f}/sc", INSIGHT_COMMENT_COLUMN: "Ajuda na definicao de janela para fixacao e venda por lote."},
        {"Indicador": "Basis regional", "Valor": f"R$ {basis_brl_saca:,.2f}/sc", INSIGHT_COMMENT_COLUMN: region.logistics_note},
        {"Indicador": "Futuro internacional", "Valor": f"{futures_quote.price:,.2f} {futures_quote.currency}", INSIGHT_COMMENT_COLUMN: "Referencia primaria do mercado externo para a cultura selecionada."},
        {"Indicador": "Cambio", "Valor": f"R$ {fx_quote.price:,.4f}", INSIGHT_COMMENT_COLUMN: "Dolar influencia premio, competitividade de exportacao e custo dolarizado."},
    ]
    return pd.DataFrame(rows)


def build_dashboard_bundle(
    commodity_name: str = DEFAULT_COMMODITY_NAME,
    region_name: str = DEFAULT_REGION_NAME,
    custom_name: str | None = None,
    custom_ticker: str | None = None,
    custom_sack_factor: float | None = None,
    custom_news_terms: list[str] | None = None,
) -> DashboardBundle:
    commodity = resolve_commodity(commodity_name, custom_name, custom_ticker, custom_sack_factor, custom_news_terms)
    region = resolve_region(region_name)
    futures_history = safe_fetch_market_history(commodity.ticker, period="6mo")
    fx_history = safe_fetch_market_history(MARKET_TICKERS["usdbrl"], period="6mo")
    basis_brl_saca = resolve_basis(region, commodity.name, commodity.default_basis_brl_saca)
    internal_history = futures_to_brl_per_sack(futures_history, fx_history, commodity.sack_factor, basis_brl_saca)
    futures_quote = compute_quote_snapshot(futures_history, commodity.ticker, commodity.label, commodity.price_unit, "Yahoo Finance")
    fx_quote = compute_quote_snapshot(fx_history, MARKET_TICKERS["usdbrl"], "USD/BRL", "BRL", "Yahoo Finance")
    internal_quote = compute_quote_snapshot(internal_history, f"{commodity.name}-{region_name}", f"{commodity.name} interno estimado", "BRL/sc", "Modelo interno com basis regional")
    assumptions = [
        "Preco interno estimado com base em futuro internacional, cambio e basis regional parametrizado.",
        "Indicadores de frete, adubo, sementes e implementos usam proxies de mercado para sinalizar pressao de custo.",
        "As noticias sao coletadas por feed publico e classificadas com heuristica simples de vies.",
        "Sempre valide a decisao comercial com a sua referencia fisica local antes de fechar operacoes.",
    ]
    return DashboardBundle(
        commodity_name=commodity.name,
        region_name=region_name,
        state_code=region.state_code,
        state_name=region.state_name,
        macro_region=region.macro_region,
        futures_quote=futures_quote,
        fx_quote=fx_quote,
        internal_quote=internal_quote,
        ohlc_internal=internal_history,
        cost_pressure=build_cost_pressure(region),
        news_items=safe_fetch_news(build_news_queries(commodity, region), limit=10),
        insight_table=build_insight_table(commodity, region, internal_history, futures_quote, fx_quote, basis_brl_saca),
        assumptions=assumptions,
    )


def sensitive_factors_frame() -> pd.DataFrame:
    return pd.DataFrame(SENSITIVE_FACTORS)
