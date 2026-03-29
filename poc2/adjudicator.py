"""CLI and verification engine for AP2 dispute resolution."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from crypto import verify
from mandates import CartMandate, IntentMandate, dict_to_cart_mandate, dict_to_intent_mandate

USER_SECRET_KEY = "user_secret_2024"
MERCHANT_SECRET_KEY = "merchant_secret_2024"
BASE_DIR = Path(__file__).resolve().parent

DISPUTE_ALIASES = {
    "1": "unauthorized",
    "unauthorized": "unauthorized",
    "unauthorized_transaction": "unauthorized",
    "2": "price",
    "price": "price",
    "price_mismatch": "price",
    "overcharged": "price",
    "3": "agent",
    "agent": "agent",
    "agent_error": "agent",
    "budget": "agent",
    "budget_exceeded": "agent",
    "4": "report",
    "report": "report",
    "full_report": "report",
}

DISPUTE_TITLES = {
    "unauthorized": "Unauthorized Transaction",
    "price": "Price Mismatch",
    "agent": "Agent Error (Exceeded Budget)",
    "report": "Full Verification Report",
}


def _payload_with_blank_fields(data_object: Any, fields_to_blank: tuple[str, ...]) -> dict[str, Any]:
    """Convert a dataclass to a dict and blank signature fields before verification."""

    payload = asdict(data_object)
    for field_name in fields_to_blank:
        payload[field_name] = ""
    return payload


def intent_signature_payload(intent: IntentMandate) -> dict[str, Any]:
    """Return the payload that the user signed for the intent."""

    return _payload_with_blank_fields(intent, ("user_signature",))


def merchant_cart_signature_payload(cart: CartMandate) -> dict[str, Any]:
    """Return the payload that the merchant signed for the cart."""

    return _payload_with_blank_fields(cart, ("merchant_signature", "user_signature"))


def user_cart_signature_payload(cart: CartMandate) -> dict[str, Any]:
    """Return the payload that the user signed for the cart."""

    return _payload_with_blank_fields(cart, ("user_signature",))


def available_case_files() -> list[Path]:
    """List bundled case files in the current project directory."""

    return sorted(BASE_DIR.glob("case_*.json"))


def resolve_case_path(filename: str) -> Path:
    """Resolve a case filename relative to this project if needed."""

    path = Path(filename)
    if path.is_absolute():
        return path
    return BASE_DIR / filename


def load_case_file(filename: str | Path) -> tuple[IntentMandate | None, CartMandate | None]:
    """Load a case file and convert it into mandate objects."""

    path = resolve_case_path(str(filename))
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        print(f"[ERROR] Case file not found: {path}")
        return None, None
    except json.JSONDecodeError as exc:
        print(f"[ERROR] Invalid JSON in {path.name}: {exc}")
        return None, None

    try:
        intent = dict_to_intent_mandate(data["intent"])
        cart = dict_to_cart_mandate(data["cart"])
    except KeyError as exc:
        print(f"[ERROR] Missing required field in {path.name}: {exc}")
        return None, None
    except TypeError as exc:
        print(f"[ERROR] Invalid mandate shape in {path.name}: {exc}")
        return None, None

    print(f"[INFO] Loaded case file: {path.name}")
    return intent, cart


def print_header(title: str) -> None:
    """Print a consistent section header."""

    print()
    print("=" * 72)
    print(title)
    print("=" * 72)


def print_case_summary(intent: IntentMandate, cart: CartMandate) -> None:
    """Print a short summary of the loaded case."""

    print_header("Case Summary")
    print(f"Intent ID:        {intent.intent_id}")
    print(f"Cart ID:          {cart.cart_id}")
    print(f"Intent Budget:    ${intent.max_amount:.2f}")
    print(f"Cart Total:       ${cart.total_amount:.2f}")
    print(f"Allowed Categories: {', '.join(intent.allowed_categories)}")
    print("Items:")
    for item in cart.items:
        line_total = item.price * item.quantity
        print(f"  - {item.description} x{item.quantity} @ ${item.price:.2f} = ${line_total:.2f}")


def print_judgment(judgment: str, reason: str) -> None:
    """Print a clearly formatted judgment block."""

    print()
    print("+" + "-" * 70 + "+")
    print(f"| FINAL JUDGMENT: {judgment:<53}|")
    print("+" + "-" * 70 + "+")
    print(reason)


class Adjudicator:
    """AP2 dispute adjudicator that validates mandate-chain evidence."""

    def __init__(self, user_secret_key: str = USER_SECRET_KEY, merchant_secret_key: str = MERCHANT_SECRET_KEY) -> None:
        self.user_secret = user_secret_key
        self.merchant_secret = merchant_secret_key

    def verify_signature(self, payload: dict[str, Any], signature: str, secret_key: str, signer_name: str) -> bool:
        """Verify a single signature and print the result."""

        is_valid = verify(payload, signature, secret_key)
        status = "VALID" if is_valid else "INVALID"
        print(f"[{'PASS' if is_valid else 'FAIL'}] {signer_name} signature: {status}")
        return is_valid

    def verify_intent_mandate(self, intent: IntentMandate) -> bool:
        """Verify the user's signature on the intent."""

        print_header("Verifying Intent Mandate")
        payload = intent_signature_payload(intent)
        return self.verify_signature(payload, intent.user_signature, self.user_secret, "User (intent)")

    def verify_cart_mandate(self, cart: CartMandate) -> tuple[bool, bool]:
        """Verify the merchant and user signatures on the cart."""

        print_header("Verifying Cart Mandate")
        merchant_valid = self.verify_signature(
            merchant_cart_signature_payload(cart),
            cart.merchant_signature,
            self.merchant_secret,
            "Merchant (cart)",
        )
        user_valid = self.verify_signature(
            user_cart_signature_payload(cart),
            cart.user_signature,
            self.user_secret,
            "User (cart)",
        )
        return merchant_valid, user_valid

    def verify_chain_integrity(self, cart: CartMandate, intent: IntentMandate) -> bool:
        """Verify that the cart points back to the correct intent."""

        print_header("Verifying Chain Integrity")
        is_valid = cart.parent_intent_id == intent.intent_id
        if is_valid:
            print(f"[PASS] Cart references the correct intent: {intent.intent_id}")
        else:
            print(
                "[FAIL] Cart references "
                f"{cart.parent_intent_id}, but the case intent is {intent.intent_id}"
            )
        return is_valid

    def verify_budget_compliance(self, cart: CartMandate, intent: IntentMandate) -> bool:
        """Verify that the cart stays inside the user's approved budget."""

        print_header("Verifying Budget Compliance")
        print(f"Intent maximum: ${intent.max_amount:.2f}")
        print(f"Cart total:     ${cart.total_amount:.2f}")
        is_valid = cart.total_amount <= intent.max_amount
        if is_valid:
            print("[PASS] Cart total stays within the signed budget.")
        else:
            overage = cart.total_amount - intent.max_amount
            print(f"[FAIL] Cart exceeds the signed budget by ${overage:.2f}.")
        return is_valid

    def generate_full_report(self, intent: IntentMandate, cart: CartMandate) -> dict[str, bool]:
        """Run the full verification suite and print a summary."""

        results = {}
        results["intent_signature_valid"] = self.verify_intent_mandate(intent)
        merchant_valid, user_valid = self.verify_cart_mandate(cart)
        results["merchant_signature_valid"] = merchant_valid
        results["user_signature_valid"] = user_valid
        results["chain_integrity_valid"] = self.verify_chain_integrity(cart, intent)
        results["budget_compliance_valid"] = self.verify_budget_compliance(cart, intent)

        print_header("Verification Summary")
        for key, value in results.items():
            label = key.replace("_", " ").title()
            print(f"[{'PASS' if value else 'FAIL'}] {label}")

        overall = all(results.values())
        results["overall_pass"] = overall
        print(f"[{'PASS' if overall else 'FAIL'}] Overall Verification")
        return results

    def adjudicate_unauthorized_transaction(self, cart: CartMandate) -> str:
        """Resolve the claim that the user never approved the purchase."""

        print_header("Adjudicating: Unauthorized Transaction")
        print("Claim: The user says they never approved this cart.")
        user_valid = self.verify_signature(
            user_cart_signature_payload(cart),
            cart.user_signature,
            self.user_secret,
            "User (cart)",
        )
        if user_valid:
            judgment = "CLAIM REJECTED"
            reason = "The user's cart signature is valid, so the final purchase approval is non-repudiable."
        else:
            judgment = "CLAIM UPHELD"
            reason = "The user's cart signature is invalid, so there is no valid cryptographic proof of final approval."
        print_judgment(judgment, reason)
        return judgment

    def adjudicate_price_mismatch(self, cart: CartMandate) -> str:
        """Resolve the claim that the merchant altered the approved cart data."""

        print_header("Adjudicating: Price Mismatch")
        print("Claim: The user says the merchant charged a different price than the signed cart.")
        merchant_valid = self.verify_signature(
            merchant_cart_signature_payload(cart),
            cart.merchant_signature,
            self.merchant_secret,
            "Merchant (cart)",
        )
        if merchant_valid:
            judgment = "CLAIM REJECTED"
            reason = "The merchant signature still matches the cart, so the price evidence was not tampered with."
        else:
            judgment = "CLAIM UPHELD"
            reason = "The merchant signature does not match the cart data, which proves the signed price evidence was altered."
        print_judgment(judgment, reason)
        return judgment

    def adjudicate_agent_error(self, cart: CartMandate, intent: IntentMandate) -> str:
        """Resolve the claim that the agent exceeded the approved budget."""

        print_header("Adjudicating: Agent Error")
        print("Claim: The user says the agent exceeded the budget in the signed intent.")
        within_budget = self.verify_budget_compliance(cart, intent)
        if within_budget:
            judgment = "CLAIM REJECTED"
            reason = "The final cart total remains inside the budget the user signed in the intent mandate."
        else:
            judgment = "CLAIM UPHELD"
            reason = "The final cart total exceeds the signed budget, so the agent violated the user's spending rule."
        print_judgment(judgment, reason)
        return judgment


def display_welcome() -> None:
    """Print the CLI banner."""

    print("=" * 72)
    print("AP2 DISPUTE RESOLUTION CENTER")
    print("=" * 72)
    print("Verify mandate chains and resolve disputes using cryptographic evidence.")


def choose_case_file() -> Path | None:
    """Interactively choose one of the bundled case files."""

    cases = available_case_files()
    if not cases:
        print("[ERROR] No case files are available in this directory.")
        return None

    print_header("Available Case Files")
    for index, case_path in enumerate(cases, start=1):
        print(f"{index}. {case_path.name}")

    while True:
        selection = input("Select a case file number (or 'q' to quit): ").strip().lower()
        if selection == "q":
            return None
        if selection.isdigit():
            index = int(selection) - 1
            if 0 <= index < len(cases):
                return cases[index]
        print("Please enter a valid case number.")


def choose_dispute_type() -> str | None:
    """Interactively choose which dispute flow to run."""

    print_header("Dispute Menu")
    print("1. Unauthorized Transaction")
    print("2. Price Mismatch (Overcharged)")
    print("3. Agent Error (Exceeded Budget)")
    print("4. Generate Full Verification Report")
    print("5. Exit")

    while True:
        selection = input("Choose an option: ").strip().lower()
        if selection == "5":
            return None
        dispute = DISPUTE_ALIASES.get(selection)
        if dispute is not None:
            return dispute
        print("Please select 1, 2, 3, 4, or 5.")


def normalize_dispute_name(value: str | None) -> str | None:
    """Normalize CLI input into a known dispute identifier."""

    if value is None:
        return None
    return DISPUTE_ALIASES.get(value.strip().lower())


def run_dispute(adjudicator: Adjudicator, dispute: str, intent: IntentMandate, cart: CartMandate) -> None:
    """Dispatch to the requested dispute flow."""

    if dispute == "unauthorized":
        adjudicator.adjudicate_unauthorized_transaction(cart)
    elif dispute == "price":
        adjudicator.adjudicate_price_mismatch(cart)
    elif dispute == "agent":
        adjudicator.adjudicate_agent_error(cart, intent)
    elif dispute == "report":
        adjudicator.generate_full_report(intent, cart)
    else:
        print(f"[ERROR] Unsupported dispute type: {dispute}")


def parse_args() -> argparse.Namespace:
    """Parse optional non-interactive CLI arguments."""

    parser = argparse.ArgumentParser(description="AP2 dispute adjudicator")
    parser.add_argument("--case", help="Case file to load, relative to this directory or an absolute path.")
    parser.add_argument(
        "--dispute",
        help="Dispute type: unauthorized, price, agent, or report. If omitted, the menu is shown.",
    )
    parser.add_argument("--list-cases", action="store_true", help="List the bundled case files and exit.")
    return parser.parse_args()


def list_cases() -> None:
    """Print the available bundled case files."""

    for case_path in available_case_files():
        print(case_path.name)


def main() -> int:
    """Run the adjudicator CLI."""

    args = parse_args()

    if args.list_cases:
        list_cases()
        return 0

    display_welcome()
    adjudicator = Adjudicator()
    scripted_dispute = normalize_dispute_name(args.dispute)

    if args.dispute and scripted_dispute is None:
        print(f"[ERROR] Unknown dispute type: {args.dispute}")
        return 1

    while True:
        case_path = resolve_case_path(args.case) if args.case else choose_case_file()
        if case_path is None:
            return 0

        intent, cart = load_case_file(case_path)
        if intent is None or cart is None:
            if args.case:
                return 1
            continue

        print_case_summary(intent, cart)

        if scripted_dispute is not None:
            run_dispute(adjudicator, scripted_dispute, intent, cart)
            return 0

        while True:
            dispute = choose_dispute_type()
            if dispute is None:
                return 0
            run_dispute(adjudicator, dispute, intent, cart)
            again = input("Analyze another dispute for this case? (yes/no): ").strip().lower()
            if again not in {"y", "yes"}:
                break

        if args.case:
            return 0

        again = input("Load another case file? (yes/no): ").strip().lower()
        if again not in {"y", "yes"}:
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
