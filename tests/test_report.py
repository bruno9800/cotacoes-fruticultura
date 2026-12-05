import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cotacoes import report  # noqa: E402


class TestReport(unittest.TestCase):
    def test_pct_change(self):
        self.assertAlmostEqual(report.pct_change(1.27, 1.23), 3.252, places=2)
        self.assertIsNone(report.pct_change(1.27, 0))

    def test_box_equivalents(self):
        self.assertIn("R$ 5,08/caixa de 4 kg", report.box_equivalents(1.27, [4, 26]))

    def test_render_includes_markets_and_no_invented_price(self):
        product = {
            "name": "Manga Tommy Atkins",
            "markets": {
                "vale": {"label": "Vale do Rio São Francisco (produtor)", "sources": []},
                "ceagesp": {"label": "São Paulo — CEAGESP (atacado)", "sources": []},
                "export": {"label": "Exportação (FOB)", "sources": []},
            },
        }
        text = report.render_report(product, "2026-12-04", {})
        self.assertIn("2026-12-04", text)
        self.assertIn("Não foi possível verificar", text)
        self.assertIn("sem valor numérico verificado", text)

    def test_render_with_evidence(self):
        product = {
            "name": "Manga Tommy Atkins",
            "markets": {
                "vale": {"label": "Vale do Rio São Francisco (produtor)", "sources": [{"name": "Embrapa", "url": "https://example.com"}]},
                "ceagesp": {"label": "São Paulo — CEAGESP (atacado)", "sources": []},
                "export": {"label": "Exportação (FOB)", "sources": []},
            },
        }
        evidence = {"vale": {"price": 1.27, "currency": "R$", "unit": "kg", "date": "semana 48/2026", "previous_price": 1.23, "box_weights": [4]}}
        text = report.render_report(product, "2026-12-04", evidence)
        self.assertIn("R$ 1,27/kg", text)
        self.assertIn("+3,3%", text)


if __name__ == "__main__":
    unittest.main()
