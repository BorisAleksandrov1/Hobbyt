"""Premium content service protected by a simulated x402 payment flow."""

from __future__ import annotations

import logging
from typing import Optional

import uvicorn
from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse

SERVICE_NAME = "Premium Patterns Service"
SERVICE_VERSION = "1.0.0"
SERVICE_PORT = 8001
PAYMENT_ADDRESS = "0xHOBBYTBAZAARPREMIUM001"
EXPECTED_PAYMENT_PROOF = "payment_proof_hobbyt_2024"

PATTERNS = {
    "rare-scarf": {
        "name": "Rare Scarf Pattern",
        "price": 0.02,
        "currency": "USDC",
        "difficulty": "Intermediate",
        "content": (
            "Cast on 48 stitches. Knit 6 rows garter stitch, then alternate "
            "4 rows moss stitch and 8 rows stockinette for 120 rows. Finish "
            "with a braided fringe on both ends."
        ),
    },
    "vintage-sweater": {
        "name": "Vintage Sweater Pattern",
        "price": 0.05,
        "currency": "USDC",
        "difficulty": "Advanced",
        "content": (
            "Work the body bottom-up in the round with a ribbed hem, add a "
            "diamond cable panel on front and back, then join sleeves using a "
            "classic raglan decrease until neckline completion."
        ),
    },
    "cozy-hat": {
        "name": "Cozy Hat Pattern",
        "price": 0.01,
        "currency": "USDC",
        "difficulty": "Beginner",
        "content": (
            "Cast on 72 stitches in the round, work 2x2 rib for 20 rows, knit "
            "plain for 40 rows, then decrease evenly every other row until 8 "
            "stitches remain and cinch closed."
        ),
    },
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | premium-service | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title=SERVICE_NAME, version=SERVICE_VERSION)


def build_payment_details(pattern_id: str, pattern: dict) -> dict:
    """Return the simulated payment instructions for a premium pattern."""
    return {
        "status": "payment_required",
        "message": "Payment is required before accessing this premium pattern.",
        "pattern_id": pattern_id,
        "resource": f"/patterns/{pattern_id}",
        "amount": pattern["price"],
        "currency": pattern["currency"],
        "asset": pattern["currency"],
        "network": "Base Sepolia",
        "address": PAYMENT_ADDRESS,
        "protocol": "x402",
        "payment_header": "X-PAYMENT",
    }


@app.get("/")
def health_check() -> dict:
    """Return service metadata used by demos and basic monitoring."""
    return {
        "service": SERVICE_NAME,
        "status": "ok",
        "version": SERVICE_VERSION,
    }


@app.get("/patterns")
def list_patterns() -> dict:
    """Return pattern metadata without exposing the premium content."""
    items = []
    for pattern_id, pattern in PATTERNS.items():
        items.append(
            {
                "id": pattern_id,
                "name": pattern["name"],
                "price": pattern["price"],
                "currency": pattern["currency"],
                "difficulty": pattern["difficulty"],
            }
        )

    logger.info("Listed %s available premium patterns", len(items))
    return {"patterns": items}


@app.get("/patterns/{pattern_id}")
def get_pattern(pattern_id: str, x_payment: Optional[str] = Header(default=None)) -> JSONResponse:
    """Gate premium content behind a simulated x402 payment challenge."""
    logger.info("Pattern request received for '%s'", pattern_id)
    pattern = PATTERNS.get(pattern_id)
    if pattern is None:
        logger.warning("Unknown pattern requested: %s", pattern_id)
        return JSONResponse(
            status_code=404,
            content={
                "status": "not_found",
                "message": f"Pattern '{pattern_id}' does not exist.",
            },
        )

    if not x_payment:
        logger.info("No payment provided for '%s'; returning 402", pattern_id)
        return JSONResponse(
            status_code=402,
            content=build_payment_details(pattern_id, pattern),
        )

    logger.info("Payment proof received for '%s'", pattern_id)
    if x_payment != EXPECTED_PAYMENT_PROOF:
        logger.warning("Invalid payment proof for '%s'", pattern_id)
        return JSONResponse(
            status_code=403,
            content={
                "status": "forbidden",
                "message": "Invalid payment proof supplied.",
            },
        )

    logger.info("Payment verified for '%s'", pattern_id)
    logger.info("Granting premium content for '%s'", pattern_id)
    return JSONResponse(
        status_code=200,
        content={
            "status": "access_granted",
            "pattern_id": pattern_id,
            "name": pattern["name"],
            "difficulty": pattern["difficulty"],
            "content": pattern["content"],
        },
    )


if __name__ == "__main__":
    print("=" * 60)
    print("Starting Premium Patterns Service")
    print(f"URL: http://127.0.0.1:{SERVICE_PORT}")
    print("Available patterns:")
    for pattern_id, pattern in PATTERNS.items():
        print(
            f"  - {pattern_id}: {pattern['name']} "
            f"({pattern['price']} {pattern['currency']})"
        )
    print("=" * 60)
    uvicorn.run(app, host="127.0.0.1", port=SERVICE_PORT)
