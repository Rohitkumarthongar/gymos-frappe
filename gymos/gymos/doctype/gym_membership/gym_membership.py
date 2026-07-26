import frappe
from frappe.model.document import Document
from frappe.utils import add_days, getdate


class GymMembership(Document):
    def validate(self):
        if self.start_date and self.membership_plan and not self.end_date:
            duration = frappe.db.get_value("Gym Membership Plan", self.membership_plan, "duration_days")
            self.end_date = add_days(self.start_date, int(duration or 0) - 1)
        if self.start_date and self.end_date and getdate(self.end_date) < getdate(self.start_date):
            frappe.throw("End Date cannot be before Start Date")
