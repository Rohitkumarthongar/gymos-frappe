import secrets

from frappe.model.document import Document


class GymBiometricDevice(Document):
    def before_insert(self):
        if not self.api_secret:
            self.api_secret = secrets.token_urlsafe(32)
