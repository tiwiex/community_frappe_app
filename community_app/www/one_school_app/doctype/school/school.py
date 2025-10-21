# Copyright (c) 2024, One School and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.website.website_generator import WebsiteGenerator

class School(WebsiteGenerator):
    def before_save(self):
        # Generate a slug for the school
        self.route = f"schools/{frappe.scrub(self.school_name)}"
    
    def get_context(self, context):
        # Add additional context for the school page
        context.no_cache = 1
        context.show_sidebar = True
        
        # Add meta tags
        context.metatags = {
            "title": f"{self.school_name} | One School",
            "description": self.description[:160] if self.description else f"Learn about {self.school_name} and its facilities."
        }
        
        # Add breadcrumbs
        context.parents = [
            {"name": "Home", "route": "/"},
            {"name": "Schools", "route": "/schools"}
        ]
        
        return context 