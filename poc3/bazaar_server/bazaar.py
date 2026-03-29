"""Bazaar discovery server for x402-enabled services."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse

BAZAAR_NAME = "The Hobbyt Bazaar"
BAZAAR_PORT = 8000
WORKSPACE_ROOT = Path(__file__).resolve().parents[1]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | bazaar-server | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title=BAZAAR_NAME, version="1.0.0")


def load_manifests() -> list[dict]:
    """Find and load all x402 service manifests under the project root."""
    services: list[dict] = []
    manifest_paths = sorted(WORKSPACE_ROOT.rglob("x402.json"))

    for manifest_path in manifest_paths:
        if "venv" in manifest_path.parts:
            continue

        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            logger.warning("Failed to read manifest %s: %s", manifest_path, exc)
            continue

        services.append(manifest)

    return services


@app.get("/")
def health_check() -> dict:
    """Return bazaar health and the current number of discoverable services."""
    services = load_manifests()
    return {
        "bazaar": BAZAAR_NAME,
        "status": "ok",
        "service_count": len(services),
    }


@app.get("/list")
def list_services() -> JSONResponse:
    """Return every discovered x402 service manifest."""
    logger.info("Received discovery request for service list")
    services = load_manifests()
    logger.info("Returning %s discovered service(s)", len(services))
    return JSONResponse(content=services)


if __name__ == "__main__":
    print("=" * 60)
    print("Starting The Hobbyt Bazaar")
    print(f"URL: http://127.0.0.1:{BAZAAR_PORT}")
    print(f"Scanning for manifests under: {WORKSPACE_ROOT}")
    print("=" * 60)
    uvicorn.run(app, host="127.0.0.1", port=BAZAAR_PORT)
