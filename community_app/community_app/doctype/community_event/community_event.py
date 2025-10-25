import frappe
from frappe.model.document import Document

class CommunityEvent(Document):
    def autoname(self):
        """Generate a friendly name for the event"""
        if self.event_title:
            # Create a clean, URL-friendly name from the event title
            import re
            from datetime import datetime
            
            # Clean the event title for use in document names
            clean_title = re.sub(r'[^a-zA-Z0-9\s-]', '', self.event_title)
            clean_title = re.sub(r'\s+', '-', clean_title.strip())
            clean_title = clean_title.lower()
            
            # Limit length to avoid issues
            if len(clean_title) > 30:
                clean_title = clean_title[:30]
            
            # Add date suffix for uniqueness (YYYY-MM-DD format)
            if self.event_date:
                # Handle both string and datetime objects
                if isinstance(self.event_date, str):
                    date_suffix = self.event_date  # Already in YYYY-MM-DD format
                else:
                    date_suffix = self.event_date.strftime('%Y-%m-%d')
            else:
                date_suffix = datetime.now().strftime('%Y-%m-%d')
            
            # Generate a unique suffix to avoid duplicates
            import hashlib
            unique_suffix = hashlib.md5(f"{self.event_title}-{self.event_date}".encode()).hexdigest()[:6]
            
            self.name = f"event-{clean_title}-{date_suffix}-{unique_suffix}"
        else:
            # Fallback to hash if no title
            super().autoname()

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
