# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def validate(doc, method):
    """Validate RSVP document"""
    
    # Validate email format
    if doc.email and not frappe.utils.validate_email_address(doc.email):
        frappe.throw(_("Please enter a valid email address"))
    
    # Validate phone number if provided
    if doc.phone and len(doc.phone) < 10:
        frappe.throw(_("Please enter a valid phone number"))
    
    # Validate number of guests
    if doc.number_of_guests and doc.number_of_guests < 1:
        frappe.throw(_("Number of guests must be at least 1"))
    
    # Check if event exists and is upcoming
    if doc.event:
        try:
            event = frappe.get_doc("Community Event", doc.event)
            if event.event_date < frappe.utils.getdate(frappe.utils.today()):
                frappe.throw(_("Cannot RSVP for past events"))
        except frappe.DoesNotExistError:
            frappe.throw(_("Event not found"))


def before_save(doc, method):
    """Set default values before saving"""
    
    # Set RSVP date to today if not set
    if not doc.rsvp_date:
        doc.rsvp_date = frappe.utils.today()
    
    # Set status to Confirmed if not set
    if not doc.status:
        doc.status = "Confirmed"


def after_insert(doc, method):
    """Actions after RSVP is created"""
    
    # Log RSVP creation
    frappe.logger().info(f"New RSVP created for event {doc.event} by {doc.full_name}")
    
    # Update event statistics if needed
    update_event_rsvp_count(doc.event)


def update_event_rsvp_count(event_name):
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
