"""Client agent that discovers x402 services and pays for premium content."""

from __future__ import annotations

import time
from typing import Any, Optional

import requests

BAZAAR_URL = "http://127.0.0.1:8000"
PAYMENT_PROOF = "payment_proof_hobbyt_2024"
DEFAULT_SEARCH_TERM = "pattern"
DEFAULT_PATTERN_ID = "rare-scarf"
REQUEST_TIMEOUT = 5


def print_banner(title: str) -> None:
    """Print a simple section divider for the demo."""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def discover_services() -> list[dict[str, Any]]:
    """Fetch available x402 services from the bazaar."""
    print_banner("STEP 1: DISCOVER SERVICES")
    try:
        response = requests.get(f"{BAZAAR_URL}/list", timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"Failed to discover services from the bazaar: {exc}")
        return []

    services = response.json()
    print(f"Discovered {len(services)} service(s).")
    for index, service in enumerate(services, start=1):
        print(
            f"{index}. {service.get('name')} | "
            f"{service.get('description')} | "
            f"{service.get('endpoint')}"
        )
    return services


def select_service(services: list[dict[str, Any]], search_term: str) -> Optional[dict[str, Any]]:
    """Pick the first service matching the requested term."""
    print_banner("STEP 2: SELECT SERVICE")
    search_term_lower = search_term.lower()

    for service in services:
        name = str(service.get("name", ""))
        description = str(service.get("description", ""))
        if search_term_lower in name.lower() or search_term_lower in description.lower():
            print(f"Selected service: {name}")
            return service

    print(f"No service matched search term '{search_term}'.")
    return None


def attempt_access_without_payment(url: str) -> Optional[dict[str, Any]]:
    """Trigger the x402 challenge and return the payment instructions."""
    print_banner("STEP 3: ACCESS WITHOUT PAYMENT")
    print(f"Requesting protected resource: {url}")

    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
    except requests.RequestException as exc:
        print(f"Failed to reach protected resource: {exc}")
        return None

    print(f"Received HTTP {response.status_code}")
    if response.status_code != 402:
        print(f"Expected 402 Payment Required, got {response.status_code} instead.")
        print(response.text)
        return None

    payment_details = response.json()
    print("Payment required. Instructions received:")
    print(f"  Amount: {payment_details.get('amount')} {payment_details.get('currency')}")
    print(f"  Address: {payment_details.get('address')}")
    print(f"  Network: {payment_details.get('network')}")
    print(f"  Header: {payment_details.get('payment_header')}")
    return payment_details


def access_with_payment(url: str, payment_proof: str) -> Optional[dict[str, Any]]:
    """Retry the request with the simulated payment proof header."""
    print_banner("STEP 5: ACCESS WITH PAYMENT")
    print(f"Retrying protected resource with X-PAYMENT header: {url}")

    try:
        response = requests.get(
            url,
            headers={"X-PAYMENT": payment_proof},
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        print(f"Failed during paid access attempt: {exc}")
        return None

    print(f"Received HTTP {response.status_code}")
    if response.status_code != 200:
        print("Paid request did not succeed.")
        print(response.text)
        return None

    payload = response.json()
    print("Premium content retrieved successfully.")
    print(f"Pattern: {payload.get('name')}")
    print(f"Difficulty: {payload.get('difficulty')}")
    print(f"Content: {payload.get('content')}")
    return payload


def main() -> None:
    """Run the full discovery -> 402 -> payment -> 200 flow."""
    print_banner("THE HOBBYT BAZAAR AGENT")

    services = discover_services()
    if not services:
        print("Agent stopped because no services were discovered.")
        return

    service = select_service(services, DEFAULT_SEARCH_TERM)
    if not service:
        print("Agent stopped because no matching service was found.")
        return

    resource_url = f"{service['endpoint']}/patterns/{DEFAULT_PATTERN_ID}"
    payment_details = attempt_access_without_payment(resource_url)
    if not payment_details:
        print("Agent stopped because payment instructions were not received.")
        return

    print_banner("STEP 4: SIMULATED PAYMENT")
    print("Processing payment...")
    time.sleep(1)
    print(
        f"Submitted {payment_details.get('amount')} {payment_details.get('currency')} "
        f"to {payment_details.get('address')}"
    )
    time.sleep(1)
    print("Payment proof generated.")

    content = access_with_payment(resource_url, PAYMENT_PROOF)
    if not content:
        print("Agent stopped because premium content could not be retrieved.")
        return

    print_banner("FLOW COMPLETE")
    print("Discovery, payment challenge, and paid access completed successfully.")


if __name__ == "__main__":
    main()
