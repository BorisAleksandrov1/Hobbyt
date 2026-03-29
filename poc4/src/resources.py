from __future__ import annotations

import json
from typing import Callable

from mcp.server.lowlevel.helper_types import ReadResourceContents
from mcp.types import Resource

from .hobbyt_api import hobbyt_api


ResourceHandler = Callable[[], list[ReadResourceContents]]


CATALOG_URI = "hobbyt://catalog"
CATEGORIES_URI = "hobbyt://categories"
STATS_URI = "hobbyt://stats"


product_catalog_resource = Resource(
    uri=CATALOG_URI,
    name="Product Catalog",
    description="Complete Hobbyt marketplace catalog in JSON format.",
    mimeType="application/json",
)

categories_resource = Resource(
    uri=CATEGORIES_URI,
    name="Categories",
    description="Available Hobbyt marketplace categories in JSON format.",
    mimeType="application/json",
)

stats_resource = Resource(
    uri=STATS_URI,
    name="Marketplace Stats",
    description="Aggregate Hobbyt marketplace statistics in JSON format.",
    mimeType="application/json",
)


def _json_resource(payload: object) -> list[ReadResourceContents]:
    return [ReadResourceContents(content=json.dumps(payload, indent=2), mime_type="application/json")]


def handle_product_catalog() -> list[ReadResourceContents]:
    return _json_resource(hobbyt_api.get_all_products())


def handle_categories() -> list[ReadResourceContents]:
    return _json_resource(hobbyt_api.get_categories())


def handle_stats() -> list[ReadResourceContents]:
    products = hobbyt_api.products
    total_products = len(products)
    average_price = round(sum(product.price for product in products) / total_products, 2)
    average_rating = round(sum(product.rating for product in products) / total_products, 2)
    in_stock = sum(1 for product in products if product.in_stock)

    return _json_resource(
        {
            "total_products": total_products,
            "average_price": average_price,
            "average_rating": average_rating,
            "in_stock_products": in_stock,
            "out_of_stock_products": total_products - in_stock,
            "category_count": len(hobbyt_api.categories),
        }
    )


RESOURCES = [product_catalog_resource, categories_resource, stats_resource]

RESOURCE_HANDLERS: dict[str, ResourceHandler] = {
    CATALOG_URI: handle_product_catalog,
    CATEGORIES_URI: handle_categories,
    STATS_URI: handle_stats,
}

