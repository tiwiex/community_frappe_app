# Copyright (c) 2023, One School and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class YouTubeVideo(Document):
    def validate(self):
        # Ensure video_id is provided
        if not self.video_id:
            frappe.throw("Video ID is required")
        
        # Ensure title is provided
        if not self.title:
            frappe.throw("Title is required")
        
        # Clean up tags if provided
        if self.tags:
            # Remove any extra whitespace and ensure comma separation
            self.tags = ", ".join([tag.strip() for tag in self.tags.replace("\n", ",").split(",") if tag.strip()])