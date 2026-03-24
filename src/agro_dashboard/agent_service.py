from __future__ import annotations

import logging
import os
from dataclasses import dataclass

from agro_dashboard.analytics import build_dashboard_bundle, resolve_commodity, resolve_region
from agro_dashboard.config import COMMODITY_PROFILES, CUSTOM_COMMODITY_NAME, DEFAULT_REGION_NAME, REGION_PROFILES


logger = logging.getLogger(__name__)

DEFAULT_AGENT_MODEL = "gpt-5.4"


class AgroAgentError(RuntimeError):
    pass


class AgroAgentConfigurationError(AgroAgentError):
    pass


class AgroAgentDependencyError(AgroAgentError):
    pass


@dataclass(frozen=True)
class AgroAgentResult:
    answer: str
    commodity_name: str
    region_name: str
    model: str
    used_market_context: bool


class AgroAgentService:
    def __init__(self, default_model: str = DEFAULT_AGENT_MODEL) -> None:
        self.default_model = default_model

    def ask(
        self,
        message: str,
        commodity_name: str,
        region_name: str = DEFAULT_REGION_NAME,
        model: str | None = None,
        custom_name: str | None = None,
        custom_ticker: str | None = None,
        custom_sack_factor: float | None = None,
        custom_news_terms: list[str] | None = None,
    ) -> AgroAgentResult:
        commodity = self._validate_commodity(
            commodity_name=commodity_name,
            custom_name=custom_name,
            custom_ticker=custom_ticker,
            custom_sack_factor=custom_sack_factor,
            custom_news_terms=custom_news_terms,
        )
        region = self._validate_region(region_name)
        self._ensure_api_key()

        agent_model = model or os.getenv("OPENAI_AGENT_MODEL", self.default_model)
        context_block, used_market_context = self._build_context(
            commodity_name=commodity.name,
            region_name=region_name,
            custom_name=custom_name,
            custom_ticker=custom_ticker,
            custom_sack_factor=custom_sack_factor,
            custom_news_terms=custom_news_terms,
        )
        instructions = self._build_instructions(context_block=context_block)

        try:
            from agents import Agent, Runner
        except ImportError as exc:
            raise AgroAgentDependencyError("A dependencia 'openai-agents' nao esta instalada.") from exc

        agent = Agent(name="Assistente Agro Brasil", model=agent_model, instructions=instructions)
        result = Runner.run_sync(agent, message)
        final_output = str(result.final_output).strip()

        return AgroAgentResult(
            answer=final_output,
            commodity_name=commodity.name,
            region_name=f"{region.state_code} - {region.name}",
            model=agent_model,
            used_market_context=used_market_context,
        )

    def _validate_commodity(self, commodity_name: str, custom_name: str | None, custom_ticker: str | None, custom_sack_factor: float | None, custom_news_terms: list[str] | None):
        return resolve_commodity(commodity_name, custom_name, custom_ticker, custom_sack_factor, custom_news_terms)

    def _validate_region(self, region_name: str):
        if region_name not in REGION_PROFILES:
            raise ValueError(f"region_name invalido. Use um destes valores: {', '.join(REGION_PROFILES)}.")
        return resolve_region(region_name)

    def _ensure_api_key(self) -> None:
        if not os.getenv("OPENAI_API_KEY"):
            raise AgroAgentConfigurationError("Defina a variavel de ambiente OPENAI_API_KEY para usar o agente.")

    def _build_context(self, commodity_name: str, region_name: str, custom_name: str | None, custom_ticker: str | None, custom_sack_factor: float | None, custom_news_terms: list[str] | None) -> tuple[str, bool]:
        region = REGION_PROFILES[region_name]
        static_context = (
            f"Cultura selecionada: {commodity_name}.\n"
            f"Praca selecionada: {region_name}.\n"
            f"UF: {region.state_code}.\n"
            f"Macroregiao: {region.macro_region}.\n"
            f"Observacao logistica local: {region.logistics_note}\n"
        )
        try:
            bundle = build_dashboard_bundle(
                commodity_name=commodity_name if commodity_name in COMMODITY_PROFILES else CUSTOM_COMMODITY_NAME,
                region_name=region_name,
                custom_name=custom_name,
                custom_ticker=custom_ticker,
                custom_sack_factor=custom_sack_factor,
                custom_news_terms=custom_news_terms,
            )
        except Exception as exc:  # pragma: no cover
            logger.warning("Nao foi possivel montar o contexto de mercado em tempo real. Usando contexto estatico.", exc_info=exc)
            return static_context, False

        market_context = (
            f"{static_context}"
            f"Preco futuro de referencia: {bundle.futures_quote.price:.2f} {bundle.futures_quote.currency}.\n"
            f"Cambio USD/BRL: {bundle.fx_quote.price:.4f}.\n"
            f"Preco interno estimado: {bundle.internal_quote.price:.2f} {bundle.internal_quote.currency}.\n"
            f"Variacao diaria do preco interno: {bundle.internal_quote.day_change_pct:.2f}%.\n"
            f"Variacao semanal do preco interno: {bundle.internal_quote.week_change_pct:.2f}%.\n"
            f"Premissas importantes: {' | '.join(bundle.assumptions)}\n"
        )
        return market_context, True

    def _build_instructions(self, context_block: str) -> str:
        return (
            "Voce e um assistente especializado em mercado agro brasileiro. "
            "Responda sempre em portugues do Brasil, com objetividade, clareza e foco pratico.\n"
            "Nao invente dados. Se a pergunta exigir algo fora do contexto fornecido, deixe isso explicito.\n"
            "Quando orientar decisao operacional ou comercial, trate a resposta como apoio analitico e "
            "recomende validacao com fontes locais antes de fechar operacoes.\n"
            "Voce pode atender qualquer estado brasileiro e culturas padrao ou customizadas configuradas pelo usuario.\n"
            "Use o contexto abaixo como referencia preferencial:\n"
            f"{context_block}"
        )
