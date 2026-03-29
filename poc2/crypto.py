"""Deterministic signing helpers shared by the AP2 simulation and adjudicator."""

from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import asdict, is_dataclass
from typing import Any


def _normalize_payload(data_object: Any) -> str:
    """Serialize a dataclass or dict into stable JSON for signing."""

    if is_dataclass(data_object):
        data_object = asdict(data_object)
    return json.dumps(data_object, sort_keys=True, separators=(",", ":"))


def sign(data_object: Any, secret_key: str) -> str:
    """Create a SHA-256 signature of the payload and shared secret."""

    payload = _normalize_payload(data_object)
    return hashlib.sha256(f"{payload}{secret_key}".encode("utf-8")).hexdigest()


def verify(data_object: Any, signature: str, secret_key: str) -> bool:
    """Check whether the provided signature matches the payload."""

    expected_signature = sign(data_object, secret_key)
    return hmac.compare_digest(expected_signature, signature)


if __name__ == "__main__":
    sample = {"message": "hello", "value": 42}
    sample_signature = sign(sample, "demo-secret")
    print(f"Signature: {sample_signature}")
    print(f"Verification: {verify(sample, sample_signature, 'demo-secret')}")
