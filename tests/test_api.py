import unittest
from pathlib import Path
import sys

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from agro_dashboard.agent_service import AgroAgentResult
from agro_dashboard.api import app, get_agent_service


class FakeAgentService:
    def ask(self, message: str, commodity_name: str, region_name: str, model: str | None = None, **kwargs) -> AgroAgentResult:
        return AgroAgentResult(
            answer=f"Resumo para '{message}' em {region_name}.",
            commodity_name=kwargs.get("custom_name") or commodity_name,
            region_name=region_name,
            model=model or "gpt-5.4",
            used_market_context=False,
        )


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        app.dependency_overrides[get_agent_service] = lambda: FakeAgentService()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()

    def test_healthcheck(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["status"], "ok")
        self.assertIn("Milho", payload["available_commodities"])
        self.assertIn("MT", payload["available_states"])
        self.assertTrue(payload["supports_custom_commodity"])

    def test_query_agent_standard_catalog(self) -> None:
        response = self.client.post(
            "/api/v1/agent/query",
            json={
                "message": "Quais fatores devo observar nesta semana?",
                "commodity_name": "Soja",
                "region_name": "MT - Sorriso",
                "model": "gpt-5.4",
            },
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["commodity_name"], "Soja")
        self.assertEqual(payload["region_name"], "MT - Sorriso")

    def test_query_agent_custom_commodity(self) -> None:
        response = self.client.post(
            "/api/v1/agent/query",
            json={
                "message": "Como monitorar sorgo?",
                "commodity_name": "Customizada",
                "region_name": "GO - Rio Verde",
                "model": "gpt-5.4",
                "custom_name": "Sorgo",
                "custom_ticker": "ZC=F",
                "custom_sack_factor": 25.4,
                "custom_news_terms": ["sorgo", "mercado de sorgo brasil"],
            },
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["commodity_name"], "Sorgo")
        self.assertEqual(payload["region_name"], "GO - Rio Verde")


if __name__ == "__main__":
    unittest.main()
