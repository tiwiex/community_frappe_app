import frappe
from frappe.model.document import Document

class CommunityNews(Document):
    def validate(self):
        if not self.title:
            frappe.throw("Title is required.")
        if not self.content:
            frappe.throw("Content is required.")
        if not self.author:
            frappe.throw("Author is required.")
        
        # Auto-generate excerpt if not provided
        if not self.excerpt and self.content:
            # Extract first 150 characters as excerpt
            import re
            # Remove HTML tags for excerpt
            clean_content = re.sub('<[^<]+?>', '', self.content)
            self.excerpt = clean_content[:150] + "..." if len(clean_content) > 150 else clean_content
        
        # Set published date when status changes to Published
        if self.status == "Published" and not self.published_date:
            self.published_date = frappe.utils.today()
    
    def on_update(self):
        # Update views count when accessed
        if self.status == "Published":
            # This could be enhanced to track actual views
            pass
