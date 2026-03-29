"""Dataclass models for AP2 intent, cart, and payment mandates."""

from dataclasses import dataclass
from typing import List

@dataclass
class CartItem:
    """Single purchasable item included in a cart mandate."""
    item_id: str
    description: str
    price: float
    quantity: int


@dataclass
class IntentMandate:
    """User authorization constraints for autonomous shopping."""
    intent_id: str
    max_amount: float
    allowed_categories: List[str]
    requires_human_approval: bool
    user_signature: str = ""


@dataclass
class CartMandate:
    """Agent-constructed cart bound to a parent user intent."""
    cart_id: str
    parent_intent_id: str
    items: List[CartItem]
    total_amount: float
    currency: str
    expiration: str
    merchant_signature: str = ""
    user_signature: str = ""


@dataclass
class PaymentMandate:
    """Final payment authorization created after all checks pass."""
    payment_id: str
    parent_cart_id: str
    amount: float
    currency: str
    human_present: bool
    agent_id: str