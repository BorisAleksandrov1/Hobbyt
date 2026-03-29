from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from src.resources import RESOURCES, handle_categories, handle_product_catalog, handle_stats  # noqa: E402
from src.server import SERVER_NAME, create_server  # noqa: E402
from src.tools import (  # noqa: E402
    TOOLS,
    handle_get_categories,
    handle_get_product_details,
    handle_get_seller_info,
    handle_get_trending,
    handle_search_products,
)


class TestMCPServer(unittest.TestCase):
    def setUp(self) -> None:
        self.server = create_server()

    def test_search_tool(self) -> None:
        result = handle_search_products({"query": "knitting", "max_price": 30})
        self.assertEqual(len(result), 1)
        self.assertIn("p001", result[0].text)

    def test_product_details_tool(self) -> None:
        result = handle_get_product_details({"product_id": "p001"})
        self.assertIn("Merino Starter Yarn Pack", result[0].text)
        self.assertIn("NordicYarns", result[0].text)

    def test_categories_tool(self) -> None:
        result = handle_get_categories()
        self.assertIn("Available Hobbyt categories", result[0].text)
        self.assertIn("Woodworking", result[0].text)

    def test_seller_info_tool(self) -> None:
        result = handle_get_seller_info({"seller_name": "NordicYarns"})
        self.assertIn("Products listed: 2", result[0].text)
        self.assertIn("Average rating: 4.80", result[0].text)

    def test_trending_tool(self) -> None:
        result = handle_get_trending({"limit": 3})
        self.assertIn("1. Merino Starter Yarn Pack (p001)", result[0].text)
        self.assertIn("2. Stoneware Clay Sampler (p009)", result[0].text)

    def test_catalog_resource(self) -> None:
        contents = handle_product_catalog()
        payload = json.loads(contents[0].content)
        self.assertEqual(len(payload), 12)
        self.assertEqual(payload[0]["id"], "p001")

    def test_categories_resource(self) -> None:
        contents = handle_categories()
        payload = json.loads(contents[0].content)
        self.assertIn("Knitting", payload)
        self.assertIn("Ceramics", payload)

    def test_stats_resource(self) -> None:
        contents = handle_stats()
        payload = json.loads(contents[0].content)
        self.assertEqual(payload["total_products"], 12)
        self.assertEqual(payload["category_count"], 7)
        self.assertGreater(payload["average_rating"], 4.0)

    def test_server_metadata(self) -> None:
        self.assertEqual(self.server.name, SERVER_NAME)
        self.assertEqual(len(TOOLS), 5)
        self.assertEqual(len(RESOURCES), 3)
        options = self.server.create_initialization_options()
        self.assertEqual(options.server_name, SERVER_NAME)


if __name__ == "__main__":
    unittest.main()

