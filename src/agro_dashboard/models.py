from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class QuoteSnapshot:
    symbol: str
    label: str
    price: float
    day_change_pct: float
    week_change_pct: float
    currency: str
    source: str


@dataclass
class DashboardBundle:
    commodity_name: str
    region_name: str
    state_code: str
    state_name: str
    macro_region: str
    futures_quote: QuoteSnapshot
    fx_quote: QuoteSnapshot
    internal_quote: QuoteSnapshot
    ohlc_internal: pd.DataFrame
    cost_pressure: pd.DataFrame
    news_items: list[dict[str, str]]
    insight_table: pd.DataFrame
    assumptions: list[str]
