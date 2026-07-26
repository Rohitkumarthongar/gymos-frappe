import frappe
from frappe.model.document import Document


class GymMember(Document):
    def validate(self):
        if self.email:
            self.email = self.email.strip().lower()
        if self.user and frappe.db.get_value("User", self.user, "enabled") != 1:
            frappe.throw("Linked user must be enabled")
