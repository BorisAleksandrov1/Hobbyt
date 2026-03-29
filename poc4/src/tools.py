from __future__ import annotations

from typing import Any, Callable

from mcp.types import TextContent, Tool

from .hobbyt_api import hobbyt_api


ToolHandler = Callable[[dict[str, Any] | None], list[TextContent]]


def _text_block(text: str) -> list[TextContent]:
    return [TextContent(type="text", text=text)]


def _format_product_summary(product: dict[str, Any]) -> str:
    availability = "Yes" if product["in_stock"] else "No"
    return (
        f"- {product['id']} | {product['name']}\n"
        f"  Category: {product['category']}\n"
        f"  Price: ${product['price']:.2f}\n"
        f"  Rating: {product['rating']:.1f}/5\n"
        f"  Seller: {product['seller']}\n"
        f"  In stock: {availability}"
    )


search_products_tool = Tool(
    name="search_products",
    description="Search Hobbyt marketplace products by text, category, price, and minimum rating.",
    inputSchema={
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Optional text to match against product names and descriptions."},
            "category": {"type": "string", "description": "Optional category filter."},
            "max_price": {"type": "number", "description": "Optional maximum price in USD."},
            "min_rating": {"type": "number", "description": "Optional minimum product rating from 0 to 5."},
        },
        "additionalProperties": False,
    },
)


def handle_search_products(arguments: dict[str, Any] | None = None) -> list[TextContent]:
    arguments = arguments or {}
    results = hobbyt_api.search_products(
        query=arguments.get("query"),
        category=arguments.get("category"),
        max_price=arguments.get("max_price"),
        min_rating=arguments.get("min_rating"),
    )
    if not results:
        return _text_block("No Hobbyt products matched the search criteria.")

    lines = [f"Found {len(results)} product(s):"]
    lines.extend(_format_product_summary(product) for product in results)
    return _text_block("\n".join(lines))


get_product_tool = Tool(
    name="get_product_details",
    description="Fetch full details for a Hobbyt product by its product ID.",
    inputSchema={
        "type": "object",
        "properties": {
            "product_id": {"type": "string", "description": "The stable Hobbyt product ID, such as p001."}
        },
        "required": ["product_id"],
        "additionalProperties": False,
    },
)


def handle_get_product_details(arguments: dict[str, Any] | None = None) -> list[TextContent]:
    arguments = arguments or {}
    product_id = str(arguments.get("product_id", "")).strip()
    if not product_id:
        return _text_block("A product_id value is required.")

    product = hobbyt_api.get_product_by_id(product_id)
    if product is None:
        return _text_block(f"No Hobbyt product was found for ID {product_id}.")

    availability = "Yes" if product["in_stock"] else "No"
    text = "\n".join(
        [
            f"Product {product['id']}: {product['name']}",
            f"Description: {product['description']}",
            f"Category: {product['category']}",
            f"Price: ${product['price']:.2f}",
            f"Seller: {product['seller']}",
            f"Rating: {product['rating']:.1f}/5",
            f"In stock: {availability}",
            f"Created at: {product['created_at']}",
        ]
    )
    return _text_block(text)


get_categories_tool = Tool(
    name="get_categories",
    description="List the available Hobbyt marketplace categories.",
    inputSchema={"type": "object", "properties": {}, "additionalProperties": False},
)


def handle_get_categories(arguments: dict[str, Any] | None = None) -> list[TextContent]:
    del arguments
    categories = hobbyt_api.get_categories()
    lines = ["Available Hobbyt categories:"]
    lines.extend(f"- {category}" for category in categories)
    return _text_block("\n".join(lines))


get_seller_tool = Tool(
    name="get_seller_info",
    description="Show summary information for a Hobbyt seller.",
    inputSchema={
        "type": "object",
        "properties": {
            "seller_name": {"type": "string", "description": "Seller display name, for example NordicYarns."}
        },
        "required": ["seller_name"],
        "additionalProperties": False,
    },
)


def handle_get_seller_info(arguments: dict[str, Any] | None = None) -> list[TextContent]:
    arguments = arguments or {}
    seller_name = str(arguments.get("seller_name", "")).strip()
    if not seller_name:
        return _text_block("A seller_name value is required.")

    seller = hobbyt_api.get_seller_info(seller_name)
    categories = ", ".join(seller["categories"]) if seller["categories"] else "None"
    text = "\n".join(
        [
            f"Seller: {seller['seller']}",
            f"Products listed: {seller['product_count']}",
            f"Average rating: {seller['average_rating']:.2f}",
            f"Categories: {categories}",
            f"In-stock products: {seller['in_stock_products']}",
        ]
    )
    return _text_block(text)


get_trending_tool = Tool(
    name="get_trending_products",
    description="Return the top-rated Hobbyt products, optionally limited to a specific count.",
    inputSchema={
        "type": "object",
        "properties": {
            "limit": {"type": "integer", "minimum": 1, "description": "How many trending products to return."}
        },
        "additionalProperties": False,
    },
)


def handle_get_trending(arguments: dict[str, Any] | None = None) -> list[TextContent]:
    arguments = arguments or {}
    limit = int(arguments.get("limit", 5))
    products = hobbyt_api.get_trending_products(limit=limit)
    if not products:
        return _text_block("No trending products are available.")

    lines = ["Trending Hobbyt products:"]
    for index, product in enumerate(products, start=1):
        lines.append(
            f"{index}. {product['name']} ({product['id']}) | ${product['price']:.2f} | "
            f"rating {product['rating']:.1f}/5 | seller {product['seller']}"
        )
    return _text_block("\n".join(lines))


TOOLS = [
    search_products_tool,
    get_product_tool,
    get_categories_tool,
    get_seller_tool,
    get_trending_tool,
]

TOOL_HANDLERS: dict[str, ToolHandler] = {
    search_products_tool.name: handle_search_products,
    get_product_tool.name: handle_get_product_details,
    get_categories_tool.name: handle_get_categories,
    get_seller_tool.name: handle_get_seller_info,
    get_trending_tool.name: handle_get_trending,
}

