from __future__ import annotations

import hashlib
import hmac
import json
import time

import frappe
from frappe import _
from frappe.utils import get_datetime

MAX_CLOCK_SKEW_SECONDS = 300


def _canonical_payload(payload: dict) -> bytes:
    return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()


def _authenticate(device_id: str, timestamp: str, nonce: str, signature: str, payload: dict):
    device_name = frappe.db.get_value(
        "Gym Biometric Device", {"device_id": device_id, "enabled": 1}, "name"
    )
    if not device_name:
        frappe.throw(_("Unknown or disabled device"), frappe.AuthenticationError)
    try:
        request_time = int(timestamp)
    except (TypeError, ValueError):
        frappe.throw(_("Invalid timestamp"), frappe.AuthenticationError)
    if abs(int(time.time()) - request_time) > MAX_CLOCK_SKEW_SECONDS:
        frappe.throw(_("Expired request"), frappe.AuthenticationError)
    nonce_key = f"gymos:device_nonce:{device_id}:{nonce}"
    if frappe.cache.get_value(nonce_key):
        frappe.throw(_("Replayed request"), frappe.AuthenticationError)
    secret = frappe.utils.password.get_decrypted_password(
        "Gym Biometric Device", device_name, "api_secret", raise_exception=True
    )
    message = f"{timestamp}.{nonce}.".encode() + _canonical_payload(payload)
    expected = hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature or ""):
        frappe.throw(_("Invalid signature"), frappe.AuthenticationError)
    frappe.cache.set_value(nonce_key, "1", expires_in_sec=MAX_CLOCK_SKEW_SECONDS)
    return frappe.get_doc("Gym Biometric Device", device_name)


@frappe.whitelist(allow_guest=True, methods=["POST"])
def ingest_events() -> dict:
    payload = frappe.request.get_json(silent=True) or {}
    device = _authenticate(
        frappe.get_request_header("X-GymOS-Device"),
        frappe.get_request_header("X-GymOS-Timestamp"),
        frappe.get_request_header("X-GymOS-Nonce"),
        frappe.get_request_header("X-GymOS-Signature"),
        payload,
    )
    accepted, duplicates, rejected = [], [], []
    for event in payload.get("events", [])[:500]:
        external_id = str(event.get("event_id", ""))[:140]
        try:
            if not external_id:
                raise ValueError("event_id is required")
            if frappe.db.exists("Gym Check In", {"external_event_id": external_id}):
                duplicates.append(external_id)
                continue
            member = frappe.db.get_value(
                "Gym Member",
                {"biometric_id": str(event.get("person_id")), "gym_branch": device.gym_branch},
                "name",
            )
            if not member:
                raise ValueError("member mapping not found")
            doc = frappe.get_doc(
                {
                    "doctype": "Gym Check In",
                    "gym_member": member,
                    "gym_branch": device.gym_branch,
                    "biometric_device": device.name,
                    "external_event_id": external_id,
                    "event_time": get_datetime(event.get("event_time")),
                    "direction": event.get("direction", "IN"),
                    "source": "Biometric",
                }
            ).insert(ignore_permissions=True)
            accepted.append({"event_id": external_id, "name": doc.name})
        except Exception as exc:
            rejected.append({"event_id": external_id, "reason": str(exc)[:200]})
    frappe.db.set_value(
        "Gym Biometric Device", device.name, "last_sync_on", frappe.utils.now(), update_modified=False
    )
    return {"accepted": accepted, "duplicates": duplicates, "rejected": rejected}
