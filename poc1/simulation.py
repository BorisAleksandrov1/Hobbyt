"""AP2 simulation flow with signing, verification, and tampering demo."""

import json
import uuid
from dataclasses import asdict

from mandates import CartItem, CartMandate, IntentMandate, PaymentMandate
from crypto import sign, verify

# Secrets for signing; in a real system these would be stored securely
USER_SECRET_KEY = "user-secret-key"
MERCHANT_SECRET_KEY = "merchant-secret-key"

# Simple product catalog
PRODUCT_CATALOG = {
    "p1": {"description": "Wireless Mouse", "price": 25.0, "category": "electronics"},
    "p2": {"description": "Water Bottle", "price": 15.0, "category": "sports"},
    "p3": {"description": "Notebook", "price": 5.0, "category": "office"},
    "p4": {"description": "Headphones", "price": 45.0, "category": "electronics"},
}


def _serialize_for_signing(obj, fields_to_clear):
    """Return a dict suitable for signing by blanking mutable signature fields."""
    data = asdict(obj)
    for field in fields_to_clear:
        if field in data:
            data[field] = ""
    return data


def _merchant_cart_payload(cart: CartMandate):
    """Return the cart payload covered by the merchant signature."""
    # The merchant signs the cart contents, not either signature field.
    return _serialize_for_signing(cart, ["merchant_signature", "user_signature"])


def _user_cart_payload(cart: CartMandate):
    """Return the cart payload covered by the user's co-signature."""
    # The user signs the merchant-approved cart, so the merchant signature stays.
    return _serialize_for_signing(cart, ["user_signature"])


def _print_json(label, obj):
    """Pretty-print a dataclass object as JSON for readable terminal output."""
    print(f"{label}:")
    print(json.dumps(asdict(obj), indent=2))


def create_user_intent():
    """Collect user constraints, build an IntentMandate, and sign it."""
    max_amount = float(input("Enter maximum spend amount: "))
    allowed = input("Enter allowed categories (comma separated): ")
    allowed_categories = [c.strip().lower() for c in allowed.split(",") if c.strip()]

    intent = IntentMandate(
        intent_id=str(uuid.uuid4()),
        max_amount=max_amount,
        allowed_categories=allowed_categories,
        requires_human_approval=True,
    )

    intent_payload = _serialize_for_signing(intent, ["user_signature"])
    intent.user_signature = sign(intent_payload, USER_SECRET_KEY)

    _print_json("Intent Mandate", intent)
    print(f"Signed Intent: {intent.user_signature}")
    return intent


def agent_finds_product(intent: IntentMandate):
    """Validate intent signature and build a cart from the first valid product."""
    # Verify intent signature
    intent_payload = _serialize_for_signing(intent, ["user_signature"])
    if not verify(intent_payload, intent.user_signature, USER_SECRET_KEY):
        print("Invalid intent signature. Agent cannot proceed.")
        return None

    # Find first product matching allowed categories and price
    for item_id, product in PRODUCT_CATALOG.items():
        if product["category"] not in intent.allowed_categories:
            continue
        if product["price"] > intent.max_amount:
            continue

        cart_item = CartItem(
            item_id=item_id,
            description=product["description"],
            price=product["price"],
            quantity=1,
        )
        total_amount = cart_item.price * cart_item.quantity
        cart = CartMandate(
            cart_id=str(uuid.uuid4()),
            parent_intent_id=intent.intent_id,
            items=[cart_item],
            total_amount=total_amount,
            currency="USD",
            expiration="2026-12-31",
        )
        _print_json("Cart built by agent", cart)
        return cart

    print("No suitable product found for the intent.")
    return None


def merchant_signs_cart(cart: CartMandate):
    """Review the cart and attach the merchant's signature."""
    _print_json("Cart presented to merchant", cart)
    payload = _merchant_cart_payload(cart)
    cart.merchant_signature = sign(payload, MERCHANT_SECRET_KEY)
    print("Merchant signed the cart.")
    return cart


def user_approves_cart(cart: CartMandate):
    """Ask for user approval and co-sign cart if approved."""
    _print_json("Cart presented to user", cart)
    approval = input("Approve cart? (yes/no): ").strip().lower()
    if approval not in {"yes", "y"}:
        print("User rejected the cart.")
        return None

    payload = _user_cart_payload(cart)
    cart.user_signature = sign(payload, USER_SECRET_KEY)
    print("User approved and co-signed the cart.")
    return cart


def process_payment(intent: IntentMandate, cart: CartMandate):
    """Run full validation chain and create PaymentMandate if all checks pass."""
    # Verify intent signature
    intent_payload = _serialize_for_signing(intent, ["user_signature"])
    if not verify(intent_payload, intent.user_signature, USER_SECRET_KEY):
        print("Payment failed: invalid intent signature.")
        return False

    # Check cart references intent
    if cart.parent_intent_id != intent.intent_id:
        print("Payment failed: cart not linked to intent.")
        return False

    # Verify merchant signature
    merchant_payload = _merchant_cart_payload(cart)
    if not verify(merchant_payload, cart.merchant_signature, MERCHANT_SECRET_KEY):
        print("Payment failed: invalid merchant signature.")
        return False

    # Verify user signature on cart
    user_payload = _user_cart_payload(cart)
    if not verify(user_payload, cart.user_signature, USER_SECRET_KEY):
        print("Payment failed: invalid user signature on cart.")
        return False

    # Verify amounts
    if cart.total_amount > intent.max_amount:
        print("Payment failed: cart exceeds authorized amount.")
        return False

    payment = PaymentMandate(
        payment_id=str(uuid.uuid4()),
        parent_cart_id=cart.cart_id,
        amount=cart.total_amount,
        currency=cart.currency,
        human_present=intent.requires_human_approval,
        agent_id="shopping-agent-1",
    )

    _print_json("Payment Mandate", payment)
    print("Payment processed successfully.")
    return True


def demonstrate_tampering():
    """Demonstrate that mutating signed data invalidates verification."""
    print("\n=== Tampering Demonstration ===")
    test_intent = IntentMandate(
        intent_id=str(uuid.uuid4()),
        max_amount=100.0,
        allowed_categories=["electronics"],
        requires_human_approval=True,
    )

    original_payload = _serialize_for_signing(test_intent, ["user_signature"])
    test_intent.user_signature = sign(original_payload, USER_SECRET_KEY)
    print("Created and signed test intent.")
    print(f"Original max_amount: {test_intent.max_amount}")

    test_intent.max_amount = 1000.0
    print(f"Tampered max_amount: {test_intent.max_amount}")

    tampered_payload = _serialize_for_signing(test_intent, ["user_signature"])
    is_valid = verify(tampered_payload, test_intent.user_signature, USER_SECRET_KEY)
    print(f"Signature valid after tampering? {is_valid}")
    if not is_valid:
        print("Tampering detected: signature verification failed as expected.")
    else:
        print("Warning: tampering was not detected.")


def main():
    """Run the end-to-end simulation, then optionally run tampering demo."""
    print("=== Secure AI Transaction Simulation ===")
    intent = create_user_intent()
    cart = agent_finds_product(intent)
    if not cart:
        print("Simulation ended: no suitable product found.")
        run_demo = input("Run tampering demo? (yes/no): ").strip().lower()
        if run_demo in {"yes", "y"}:
            demonstrate_tampering()
        return

    cart = merchant_signs_cart(cart)
    cart = user_approves_cart(cart)
    if not cart:
        print("Simulation ended: user rejected the cart.")
        run_demo = input("Run tampering demo? (yes/no): ").strip().lower()
        if run_demo in {"yes", "y"}:
            demonstrate_tampering()
        return

    payment_ok = process_payment(intent, cart)
    if payment_ok:
        print("Final result: transaction completed successfully.")
    else:
        print("Final result: transaction failed.")

    run_demo = input("Run tampering demo? (yes/no): ").strip().lower()
    if run_demo in {"yes", "y"}:
        demonstrate_tampering()


if __name__ == "__main__":
    main()
