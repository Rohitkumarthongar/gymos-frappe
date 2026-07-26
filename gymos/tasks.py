from __future__ import annotations

import frappe
from frappe.utils import add_days, getdate, nowdate


def update_membership_statuses() -> None:
    today = getdate(nowdate())
    memberships = frappe.get_all(
        "Gym Membership",
        filters={"status": ["in", ["Active", "Frozen"]]},
        fields=["name", "end_date", "freeze_until", "status"],
    )
    for row in memberships:
        status = row.status
        if row.end_date and getdate(row.end_date) < today:
            status = "Expired"
        elif status == "Frozen" and row.freeze_until and getdate(row.freeze_until) < today:
            status = "Active"
        if status != row.status:
            frappe.db.set_value("Gym Membership", row.name, "status", status, update_modified=False)


def queue_renewal_reminders() -> None:
    target = add_days(nowdate(), 7)
    for membership in frappe.get_all(
        "Gym Membership",
        filters={"status": "Active", "end_date": target},
        fields=["name", "gym_member"],
    ):
        frappe.enqueue(
            "gymos.tasks.send_renewal_reminder",
            queue="short",
            membership=membership.name,
            enqueue_after_commit=True,
        )


def send_renewal_reminder(membership: str) -> None:
    doc = frappe.get_doc("Gym Membership", membership)
    member = frappe.get_doc("Gym Member", doc.gym_member)
    if member.email:
        frappe.sendmail(
            recipients=[member.email],
            subject="Your gym membership expires soon",
            message=f"Your membership expires on {doc.end_date}. Please renew to avoid interruption.",
        )


def process_expiry_notifications() -> None:
    # Reserved for channel-specific WhatsApp/SMS adapters.
    return
