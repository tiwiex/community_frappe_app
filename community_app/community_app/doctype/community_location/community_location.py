# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CommunityLocation(Document):
    def validate(self):
        # Ensure location name is unique
        if frappe.db.exists("Community Location", {"location_name": self.location_name, "name": ["!=", self.name]}):
            frappe.throw(f"Location with name '{self.location_name}' already exists")
    
    def before_save(self):
        # Auto-generate display name
        if not self.location_name:
            self.location_name = f"{self.address}, {self.city}" if self.address else self.city
