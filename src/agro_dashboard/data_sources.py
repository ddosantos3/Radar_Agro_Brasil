from __future__ import annotations

from datetime import datetime, timedelta, timezone
from urllib.parse import quote_plus
from xml.etree import ElementTree

import pandas as pd
import requests
import streamlit as st
import yfinance as yf


UTC = timezone.utc


def _normalize_history(history: pd.DataFrame) -> pd.DataFrame:
    if history.empty:
        return history
    normalized = history.copy()
    try:
        normalized.index = pd.to_datetime(normalized.index).tz_localize(None)
    except TypeError:
        normalized.index = pd.to_datetime(normalized.index)
    return normalized


@st.cache_data(ttl=900, show_spinner=False)
def fetch_market_history(ticker: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    history = yf.Ticker(ticker).history(period=period, interval=interval, auto_adjust=False)
    history = _normalize_history(history)
    if history.empty:
        raise ValueError(f"Nenhum historico retornado para {ticker}.")
    required = ["Open", "High", "Low", "Close"]
    if any(column not in history.columns for column in required):
        raise ValueError(f"Historico incompleto para {ticker}.")
    return history[required].dropna()


def _news_effect(title: str, summary: str) -> str:
    combined = f"{title} {summary}".lower()
    positive_terms = ["alta", "demanda", "exporta", "recorde", "compra", "valoriz"]
    negative_terms = ["queda", "embargo", "seca", "chuva", "atraso", "gargalo", "greve", "custo"]
    positive_score = sum(term in combined for term in positive_terms)
    negative_score = sum(term in combined for term in negative_terms)
    if positive_score > negative_score:
        return "Vies de alta"
    if negative_score > positive_score:
        return "Vies de pressao/cautela"
    return "Vies neutro"


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_news(queries: tuple[str, ...], limit: int = 12) -> list[dict[str, str]]:
    session = requests.Session()
    items: list[dict[str, str]] = []
    cutoff = datetime.now(UTC) - timedelta(days=7)

    for query in queries:
        url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
        response = session.get(url, timeout=10)
        response.raise_for_status()
        root = ElementTree.fromstring(response.content)
        for item in root.findall(".//item"):
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            description = (item.findtext("description") or "").strip()
            try:
                published = datetime.strptime(pub_date, "%a, %d %b %Y %H:%M:%S %Z").replace(tzinfo=UTC)
            except ValueError:
                published = datetime.now(UTC)
            if published < cutoff:
                continue
            items.append(
                {
                    "title": title,
                    "link": link,
                    "published_at": published,
                    "published": published.strftime("%d/%m %H:%M"),
                    "summary": description,
                    "effect": _news_effect(title, description),
                }
            )

    unique: dict[str, dict[str, str]] = {}
    for item in items:
        unique.setdefault(item["title"], item)
    ordered = sorted(unique.values(), key=lambda row: row["published_at"], reverse=True)
    return [
        {
            "title": item["title"],
            "link": item["link"],
            "published": item["published"],
            "summary": item["summary"],
            "effect": item["effect"],
        }
        for item in ordered[:limit]
    ]


def safe_fetch_news(queries: tuple[str, ...], limit: int = 12) -> list[dict[str, str]]:
    try:
        return fetch_news(queries=queries, limit=limit)
    except Exception:
        return [
            {
                "title": "Feed de noticias indisponivel no momento",
                "link": "",
                "published": datetime.now().strftime("%d/%m %H:%M"),
                "summary": "Verifique a conexao com a internet ou tente novamente em alguns minutos.",
                "effect": "Vies neutro",
            }
        ]


def safe_fetch_market_history(ticker: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    try:
        return fetch_market_history(ticker=ticker, period=period, interval=interval)
    except Exception as exc:
        raise RuntimeError(f"Falha ao buscar dados para {ticker}: {exc}") from exc
