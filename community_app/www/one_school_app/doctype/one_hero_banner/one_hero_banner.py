import frappe
from frappe.model.document import Document

class OneHeroBanner(Document):
    def validate(self):
        # Ensure image is provided
        if not self.image:
            frappe.throw("Banner Image is required")
            
        # Ensure video link is provided if video button is shown
        if self.show_video_button and not self.video_link:
            frappe.throw("Video Link is required when video button is enabled")
            
        # Ensure display order is positive
        if self.display_order < 1:
            frappe.throw("Display Order must be a positive number") 