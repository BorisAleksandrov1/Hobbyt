from __future__ import annotations

import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from src.hobbyt_api import HobbytAPI  # noqa: E402


class TestHobbytAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.api = HobbytAPI()

    def test_search(self) -> None:
        results = self.api.search_products(query="yarn", max_price=30, min_rating=4.5)
        self.assertGreater(len(results), 0)
        self.assertTrue(all(result["price"] <= 30 for result in results))
        self.assertTrue(all(result["rating"] >= 4.5 for result in results))
        self.assertTrue(any(result["id"] == "p001" for result in results))

    def test_categories(self) -> None:
        categories = self.api.get_categories()
        self.assertEqual(len(categories), 7)
        self.assertIn("Knitting", categories)
        self.assertIn("General Crafts", categories)

    def test_product_details(self) -> None:
        product = self.api.get_product_by_id("p001")
        self.assertIsNotNone(product)
        self.assertEqual(product["name"], "Merino Starter Yarn Pack")
        self.assertEqual(product["seller"], "NordicYarns")


if __name__ == "__main__":
    unittest.main()

