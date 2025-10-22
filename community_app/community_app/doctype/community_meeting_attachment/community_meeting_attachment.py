# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CommunityMeetingAttachment(Document):
    def validate(self):
        # Ensure attachment name is not empty
        if not self.attachment_name:
            frappe.throw("Attachment Name is required")
        
        # Ensure attachment file is provided
        if not self.attachment_file:
            frappe.throw("Attachment File is required")