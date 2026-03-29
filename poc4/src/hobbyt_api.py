from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


def _utc_timestamp() -> str:
    """Return a stable ISO 8601 UTC timestamp string."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass(frozen=True, slots=True)
class Product:
    """Marketplace product stored by the mock Hobbyt API."""

    id: str
    name: str
    description: str
    price: float
    category: str
    seller: str
    rating: float
    in_stock: bool
    created_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class HobbytAPI:
    """Simple in-memory marketplace backend used by the MCP server."""

    def __init__(self) -> None:
        self.categories = [
            "Knitting",
            "Woodworking",
            "Jewelry",
            "Painting",
            "Ceramics",
            "Sewing",
            "General Crafts",
        ]
        self.products = self._initialize_products()

    def _initialize_products(self) -> list[Product]:
        created_at = _utc_timestamp()
        return [
            Product(
                id="p001",
                name="Merino Starter Yarn Pack",
                description="Soft merino yarn bundle with three coordinated colors for beginner knitting projects.",
                price=24.50,
                category="Knitting",
                seller="NordicYarns",
                rating=4.9,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p002",
                name="Bamboo Circular Needle Set",
                description="Lightweight bamboo circular needles sized for scarves, hats, and shawls.",
                price=18.00,
                category="Knitting",
                seller="NordicYarns",
                rating=4.7,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p003",
                name="Walnut Carving Chisel Trio",
                description="Three hand-finished chisels for whittling and small woodworking details.",
                price=39.99,
                category="Woodworking",
                seller="ForestForge",
                rating=4.8,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p004",
                name="Mini Hardwood Panel Pack",
                description="Six smooth hardwood panels sized for ornaments, signs, and laser engraving.",
                price=22.75,
                category="Woodworking",
                seller="ForestForge",
                rating=4.5,
                in_stock=False,
                created_at=created_at,
            ),
            Product(
                id="p005",
                name="Sterling Wire and Bead Kit",
                description="Jewelry starter set with sterling wire, clasps, and glass accent beads.",
                price=31.20,
                category="Jewelry",
                seller="LumenBeads",
                rating=4.6,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p006",
                name="Sea Glass Pendant Blanks",
                description="Pendant tray blanks with sea glass inserts for custom necklace making.",
                price=14.80,
                category="Jewelry",
                seller="LumenBeads",
                rating=4.4,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p007",
                name="Gouache Landscape Starter Box",
                description="Curated gouache paint set with palette, paper, and blending guide.",
                price=28.00,
                category="Painting",
                seller="BrushBloom",
                rating=4.8,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p008",
                name="Linen Canvas Duo",
                description="Two primed linen canvases ready for acrylic or oil painting.",
                price=19.95,
                category="Painting",
                seller="BrushBloom",
                rating=4.5,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p009",
                name="Stoneware Clay Sampler",
                description="Three clay bodies for wheel throwing, hand building, and glaze tests.",
                price=26.40,
                category="Ceramics",
                seller="ClayHarbor",
                rating=4.9,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p010",
                name="Tailor's Marking and Thread Set",
                description="Fabric chalk, tracing wheel, and color-matched thread spools for garment sewing.",
                price=16.30,
                category="Sewing",
                seller="StitchNest",
                rating=4.3,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p011",
                name="Quilting Fat Quarter Bundle",
                description="Five coordinated cotton fat quarters for quilts, bags, and patchwork projects.",
                price=21.60,
                category="Sewing",
                seller="StitchNest",
                rating=4.7,
                in_stock=True,
                created_at=created_at,
            ),
            Product(
                id="p012",
                name="Botanical Scrapbook Embellishment Pack",
                description="Pressed-flower themed stickers, tags, ribbons, and journaling cards.",
                price=12.50,
                category="General Crafts",
                seller="MakerMosaic",
                rating=4.2,
                in_stock=True,
                created_at=created_at,
            ),
        ]

    def get_all_products(self) -> list[dict[str, Any]]:
        return [product.to_dict() for product in self.products]

    def search_products(
        self,
        query: str | None = None,
        category: str | None = None,
        max_price: float | None = None,
        min_rating: float | None = None,
    ) -> list[dict[str, Any]]:
        normalized_query = (query or "").strip().lower()
        normalized_category = (category or "").strip().lower()
        results: list[dict[str, Any]] = []

        for product in self.products:
            haystack = " ".join([product.id, product.name, product.description, product.seller]).lower()
            if normalized_query and normalized_query not in haystack:
                continue
            if normalized_category and product.category.lower() != normalized_category:
                continue
            if max_price is not None and product.price > max_price:
                continue
            if min_rating is not None and product.rating < min_rating:
                continue
            results.append(product.to_dict())

        return results

    def get_product_by_id(self, product_id: str) -> dict[str, Any] | None:
        for product in self.products:
            if product.id == product_id:
                return product.to_dict()
        return None

    def get_categories(self) -> list[str]:
        return list(self.categories)

    def get_seller_info(self, seller_name: str) -> dict[str, Any]:
        matches = [product for product in self.products if product.seller.lower() == seller_name.lower()]
        if not matches:
            return {
                "seller": seller_name,
                "product_count": 0,
                "average_rating": 0.0,
                "categories": [],
                "in_stock_products": 0,
            }

        average_rating = sum(product.rating for product in matches) / len(matches)
        return {
            "seller": matches[0].seller,
            "product_count": len(matches),
            "average_rating": round(average_rating, 2),
            "categories": sorted({product.category for product in matches}),
            "in_stock_products": sum(1 for product in matches if product.in_stock),
        }

    def get_trending_products(self, limit: int = 5) -> list[dict[str, Any]]:
        safe_limit = max(limit, 0)
        ranked = sorted(self.products, key=lambda product: (-product.rating, product.price, product.id))
        return [product.to_dict() for product in ranked[:safe_limit]]


hobbyt_api = HobbytAPI()

