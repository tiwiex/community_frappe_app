# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CommunityMeetings(Document):
    def validate(self):
        # Ensure meeting title is not empty
        if not self.meeting_title:
            frappe.throw("Meeting Title is required")
    
    def before_save(self):
        # Auto-generate meeting title if not provided
        if not self.meeting_title:
            self.meeting_title = f"{self.meeting_type} - {frappe.utils.format_date(self.meeting_date)}"
    
    def on_update(self):
        # Update related records if needed
        if self.status == "Published":
            self.update_related_records()
    
    def update_related_records(self):
        """Update related records when meeting is published"""
        # This can be used to update statistics or other related data
        pass
