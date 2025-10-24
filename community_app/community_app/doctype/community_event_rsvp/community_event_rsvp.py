# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class CommunityEventRSVP(Document):
    def autoname(self):
        """Generate a readable name for the RSVP"""
        if self.event and self.full_name:
            # Get the event title
            try:
                event_doc = frappe.get_doc("Community Event", self.event)
                event_title = event_doc.event_title
                
                # Create a readable name: EventTitle-AttendeeName
                # Clean the names for use in document names
                clean_event_title = frappe.scrub(event_title).replace('-', '').replace('_', '')[:20]
                clean_attendee_name = frappe.scrub(self.full_name).replace('-', '').replace('_', '')[:15]
                
                # Generate a unique suffix to avoid duplicates
                import hashlib
                unique_suffix = hashlib.md5(f"{self.event}-{self.full_name}-{self.email}".encode()).hexdigest()[:6]
                
                self.name = f"{clean_event_title}-{clean_attendee_name}-{unique_suffix}"
                
            except frappe.DoesNotExistError:
                # Fallback to hash if event not found
                super().autoname()
        else:
            # Fallback to hash if required fields not available
            super().autoname()

    def validate(self):
        """Validate RSVP document"""
        
        # Validate email format
        if self.email and not frappe.utils.validate_email_address(self.email):
            frappe.throw(_("Please enter a valid email address"))
        
        # Validate phone number if provided
        if self.phone and len(self.phone) < 10:
            frappe.throw(_("Please enter a valid phone number"))
        
        # Validate number of guests
        if self.number_of_guests and self.number_of_guests < 1:
            frappe.throw(_("Number of guests must be at least 1"))
        
        # Check if event exists and is upcoming
        if self.event:
            try:
                event = frappe.get_doc("Community Event", self.event)
                if event.event_date < frappe.utils.getdate(frappe.utils.today()):
                    frappe.throw(_("Cannot RSVP for past events"))
            except frappe.DoesNotExistError:
                frappe.throw(_("Event not found"))

    def before_save(self):
        """Set default values before saving"""
        
        # Set RSVP date to today if not set
        if not self.rsvp_date:
            self.rsvp_date = frappe.utils.today()
        
        # Set status to Confirmed if not set
        if not self.status:
            self.status = "Confirmed"

    def after_insert(self):
        """Actions after RSVP is created"""
        
        # Log RSVP creation
        frappe.logger().info(f"New RSVP created for event {self.event} by {self.full_name}")
        
        # Update event statistics if needed
        self.update_event_rsvp_count(self.event)

    def update_event_rsvp_count(self, event_name):
        """Update RSVP count for the event"""
        
        try:
            # Count confirmed RSVPs
            confirmed_count = frappe.db.count("Community Event RSVP", {
                "event": event_name,
                "status": "Confirmed",
                "rsvp_status": "Yes"
            })
            
            # Update event with RSVP count (if field exists)
            event = frappe.get_doc("Community Event", event_name)
            if hasattr(event, 'rsvp_count'):
                event.rsvp_count = confirmed_count
                event.save(ignore_permissions=True)
                
        except Exception as e:
            frappe.logger().error(f"Failed to update RSVP count for event {event_name}: {str(e)}")
