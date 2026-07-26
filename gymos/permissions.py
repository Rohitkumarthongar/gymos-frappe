from __future__ import annotations

import frappe


def _allowed_branches(user: str) -> list[str]:
    if user == "Administrator":
        return []
    return frappe.get_all(
        "User Permission",
        filters={"user": user, "allow": "Gym Branch", "applicable_for": ["in", ["", None]]},
        pluck="for_value",
    )


def branch_condition(user: str | None = None) -> str:
    user = user or frappe.session.user
    branches = _allowed_branches(user)
    if user == "Administrator" or not branches:
        return ""
    escaped = ", ".join(frappe.db.escape(branch) for branch in branches)
    return f"`tabGym Member`.`gym_branch` in ({escaped})"


def has_branch_permission(doc, user: str | None = None, permission_type: str | None = None) -> bool:
    user = user or frappe.session.user
    branches = _allowed_branches(user)
    return user == "Administrator" or not branches or doc.gym_branch in branches
