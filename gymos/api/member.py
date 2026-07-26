from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import nowdate


def _current_member() -> str:
    if frappe.session.user == "Guest":
        frappe.throw(_("Authentication required"), frappe.AuthenticationError)
    member = frappe.db.get_value("Gym Member", {"user": frappe.session.user}, "name")
    if not member:
        frappe.throw(_("No Gym Member is linked to this account"), frappe.PermissionError)
    return member


@frappe.whitelist()
def dashboard() -> dict:
    member = _current_member()
    profile = frappe.get_doc("Gym Member", member)
    membership = frappe.get_all(
        "Gym Membership",
        filters={"gym_member": member, "status": ["in", ["Active", "Frozen"]]},
        fields=["name", "status", "start_date", "end_date", "membership_plan", "gym_branch"],
        order_by="end_date desc",
        limit=1,
    )
    check_ins = frappe.get_all(
        "Gym Check In",
        filters={"gym_member": member},
        fields=["event_time", "direction", "gym_branch"],
        order_by="event_time desc",
        limit=10,
    )
    return {
        "member": {
            "name": profile.name,
            "full_name": profile.full_name,
            "email": profile.email,
            "mobile": profile.mobile,
            "gym_branch": profile.gym_branch,
        },
        "membership": membership[0] if membership else None,
        "recent_check_ins": check_ins,
        "server_date": nowdate(),
    }


@frappe.whitelist(methods=["POST"])
def qr_token() -> dict:
    member = _current_member()
    token = frappe.generate_hash(length=32)
    frappe.cache.set_value(f"gymos:qr:{token}", member, expires_in_sec=60)
    return {"token": token, "expires_in": 60}
