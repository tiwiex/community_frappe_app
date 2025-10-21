import frappe
from frappe.model.document import Document

class CommunityEvent(Document):
    def validate(self):
        if not self.event_title:
            frappe.throw("Event Title is required.")
        if not self.event_date:
            frappe.throw("Event Date is required.")
        
        # Validate that end time is after start time
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            frappe.throw("End time must be after start time.")
        
        # Validate registration deadline is before event date
        if self.registration_deadline and self.event_date and self.registration_deadline >= self.event_date:
            frappe.throw("Registration deadline must be before the event date.")
