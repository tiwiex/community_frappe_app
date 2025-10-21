import frappe
from frappe.model.document import Document

class OneSchoolSettings(Document):
    def validate(self):
        # Add any validation logic here
        if not self.paystack_public_key or not self.paystack_secret_key:
            frappe.throw("Both Paystack Public Key and Secret Key are required")
        
        # Validate YouTube API key if provided
        if self.youtube_api_key:
            # You could add additional validation here if needed
            pass
