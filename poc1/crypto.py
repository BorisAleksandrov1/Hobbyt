"""Signature utilities for deterministic payload signing and verification."""

import hashlib
import json
from dataclasses import asdict, is_dataclass


def _normalize_payload(data_object):
    """Return a JSON string with stable ordering from dicts or dataclasses."""
    if is_dataclass(data_object):
        data_object = asdict(data_object)
    # Stable serialization is required so the same logical data signs to same hash.
    return json.dumps(data_object, sort_keys=True, separators=(",", ":"))


def sign(data_object, secret_key):
    """Create a SHA-256 signature of the payload + secret key."""
    data_string = _normalize_payload(data_object)
    # Secret key is concatenated for a simple shared-secret signing model.
    message = f"{data_string}{secret_key}".encode()
    return hashlib.sha256(message).hexdigest()


def verify(data_object, signature, secret_key):
    """Validate a signature by recomputing it for the same payload and key."""
    expected_signature = sign(data_object, secret_key)
    # Verification succeeds only if recomputed signature matches exactly.
    return expected_signature == signature


if __name__ == "__main__":
    from dataclasses import dataclass

    @dataclass
    class SampleData:
        user: str
        amount: float
        currency: str

    payload = SampleData(user="alice", amount=125.50, currency="USD")
    key = "super-secret-key"

    sig = sign(payload, key)
    print(f"Signature: {sig}")
    print(f"Verification: {verify(payload, sig, key)}")
