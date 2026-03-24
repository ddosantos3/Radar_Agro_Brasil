from __future__ import annotations

import logging

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from agro_dashboard.agent_service import (
    DEFAULT_AGENT_MODEL,
    AgroAgentConfigurationError,
    AgroAgentDependencyError,
    AgroAgentError,
    AgroAgentResult,
    AgroAgentService,
)
from agro_dashboard.config import COMMODITY_PROFILES, CUSTOM_COMMODITY_NAME, REGION_PROFILES, list_state_codes


logger = logging.getLogger(__name__)

app = FastAPI(
    title="Radar Agro Agent API",
    version="2.0.0",
    description="API em FastAPI para consultas analiticas do dominio agro com escopo nacional.",
)


class AgentQueryRequest(BaseModel):
    message: str = Field(..., min_length=3, max_length=4000)
    commodity_name: str = Field(default="Milho")
    region_name: str = Field(default="MT - Sorriso")
    model: str = Field(default=DEFAULT_AGENT_MODEL, min_length=3, max_length=100)
    custom_name: str | None = None
    custom_ticker: str | None = None
    custom_sack_factor: float | None = Field(default=None, gt=0)
    custom_news_terms: list[str] | None = None


class AgentQueryResponse(BaseModel):
    answer: str
    commodity_name: str
    region_name: str
    model: str
    used_market_context: bool


class HealthResponse(BaseModel):
    status: str
    available_commodities: list[str]
    available_regions: list[str]
    available_states: list[str]
    supports_custom_commodity: bool



def get_agent_service() -> AgroAgentService:
    return AgroAgentService()



def _to_response(result: AgroAgentResult) -> AgentQueryResponse:
    return AgentQueryResponse(
        answer=result.answer,
        commodity_name=result.commodity_name,
        region_name=result.region_name,
        model=result.model,
        used_market_context=result.used_market_context,
    )


@app.get("/health", response_model=HealthResponse)
def healthcheck() -> HealthResponse:
    return HealthResponse(
        status="ok",
        available_commodities=sorted(COMMODITY_PROFILES.keys()) + [CUSTOM_COMMODITY_NAME],
        available_regions=sorted(REGION_PROFILES.keys()),
        available_states=list_state_codes(),
        supports_custom_commodity=True,
    )


@app.post("/api/v1/agent/query", response_model=AgentQueryResponse)
def query_agent(payload: AgentQueryRequest, service: AgroAgentService = Depends(get_agent_service)) -> AgentQueryResponse:
    try:
        result = service.ask(
            message=payload.message,
            commodity_name=payload.commodity_name,
            region_name=payload.region_name,
            model=payload.model,
            custom_name=payload.custom_name,
            custom_ticker=payload.custom_ticker,
            custom_sack_factor=payload.custom_sack_factor,
            custom_news_terms=payload.custom_news_terms,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (AgroAgentConfigurationError, AgroAgentDependencyError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AgroAgentError as exc:
        logger.exception("Falha controlada ao executar agente")
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        logger.exception("Falha inesperada ao executar agente")
        raise HTTPException(status_code=500, detail="Falha inesperada ao executar o agente.") from exc

    return _to_response(result)
