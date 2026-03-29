"""Dataclass models and loaders for AP2 adjudication cases."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class CartItem:
    """Single line item in a cart mandate."""

    item_id: str
    description: str
    price: float
    quantity: int


@dataclass
class IntentMandate:
    """User-authored rules for what an agent may purchase."""

    intent_id: str
    max_amount: float
    allowed_categories: list[str]
    requires_human_approval: bool
    user_signature: str = ""


@dataclass
class CartMandate:
    """Merchant-provided cart linked to a previously signed intent."""

    cart_id: str
    parent_intent_id: str
    items: list[CartItem]
    total_amount: float
    currency: str
    expiration: str
    merchant_signature: str = ""
    user_signature: str = ""


def dict_to_cart_item(item_data: dict[str, Any]) -> CartItem:
    """Convert a JSON dictionary into a CartItem object."""

    return CartItem(**item_data)


def dict_to_intent_mandate(data: dict[str, Any]) -> IntentMandate:
    """Convert a JSON dictionary into an IntentMandate object."""

    return IntentMandate(**data)


def dict_to_cart_mandate(data: dict[str, Any]) -> CartMandate:
    """Convert a JSON dictionary into a CartMandate with CartItem objects."""

    items = [dict_to_cart_item(item) for item in data["items"]]
    return CartMandate(
        cart_id=data["cart_id"],
        parent_intent_id=data["parent_intent_id"],
        items=items,
        total_amount=data["total_amount"],
        currency=data["currency"],
        expiration=data["expiration"],
        merchant_signature=data.get("merchant_signature", ""),
        user_signature=data.get("user_signature", ""),
    )
