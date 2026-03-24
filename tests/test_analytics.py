import unittest
from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = PROJECT_ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from agro_dashboard.analytics import compute_quote_snapshot, futures_to_brl_per_sack, resolve_commodity


class AnalyticsTests(unittest.TestCase):
    def test_compute_quote_snapshot(self) -> None:
        frame = pd.DataFrame({"Close": [10.0, 11.0, 12.0, 13.0, 14.0, 15.0]})
        snapshot = compute_quote_snapshot(frame, "TEST", "Teste", "BRL", "unit-test")
        self.assertEqual(snapshot.price, 15.0)
        self.assertAlmostEqual(snapshot.day_change_pct, (15.0 / 14.0 - 1.0) * 100, places=5)
        self.assertAlmostEqual(snapshot.week_change_pct, (15.0 / 10.0 - 1.0) * 100, places=5)

    def test_futures_to_brl_per_sack(self) -> None:
        futures = pd.DataFrame({"Open": [500.0, 520.0], "High": [510.0, 525.0], "Low": [495.0, 515.0], "Close": [505.0, 522.0]}, index=pd.date_range("2026-01-01", periods=2, freq="D"))
        fx = pd.DataFrame({"Open": [5.0, 5.1], "High": [5.0, 5.1], "Low": [5.0, 5.1], "Close": [5.0, 5.1]}, index=pd.date_range("2026-01-01", periods=2, freq="D"))
        result = futures_to_brl_per_sack(futures, fx, 25.0, -2.0)
        self.assertAlmostEqual(result.iloc[0]["Close"], (505.0 * 5.0 / 25.0) - 2.0, places=5)
        self.assertAlmostEqual(result.iloc[1]["Open"], (520.0 * 5.1 / 25.0) - 2.0, places=5)

    def test_resolve_custom_commodity(self) -> None:
        commodity = resolve_commodity(
            commodity_name="Customizada",
            custom_name="Sorgo",
            custom_ticker="ZC=F",
            custom_sack_factor=25.4,
            custom_news_terms=["sorgo", "mercado de sorgo brasil"],
        )
        self.assertEqual(commodity.name, "Sorgo")
        self.assertEqual(commodity.ticker, "ZC=F")
        self.assertEqual(commodity.sack_factor, 25.4)


if __name__ == "__main__":
    unittest.main()
