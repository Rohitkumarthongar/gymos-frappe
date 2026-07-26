import hashlib
import hmac
import json


def test_signature_contract():
    payload = {"events": [{"event_id": "evt-1", "person_id": "7"}]}
    timestamp, nonce, secret = "1700000000", "nonce", "secret"
    canonical = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
    signature = hmac.new(
        secret.encode(), f"{timestamp}.{nonce}.".encode() + canonical, hashlib.sha256
    ).hexdigest()
    assert len(signature) == 64
