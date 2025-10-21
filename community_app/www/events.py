# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def get_context(context):
    context.title = "Community Events"
    context.events = frappe.get_all(
        "Community Event",
        fields=[
            "name", "event_title", "event_date", "start_time", 
            "location", "event_type", "status", "event_description", 
            "organizer_name", "organizer_email", "organizer_phone"
        ],
        order_by="event_date desc"
    )
    
    # Get upcoming events
    context.upcoming_events = frappe.get_all(
        "Community Event",
        fields=[
            "name", "event_title", "event_date", "start_time", 
            "location", "event_type", "event_description"
        ],
        filters={"event_date": [">=", frappe.utils.today()]},
        order_by="event_date asc",
        limit=5
    )
    
    # Get event statistics
    context.total_events = frappe.db.count("Community Event")
    context.upcoming_count = frappe.db.count("Community Event", {"event_date": [">=", frappe.utils.today()]})
    context.past_events = frappe.db.count("Community Event", {"event_date": ["<", frappe.utils.today()]})
    
    # Get community settings
    try:
        context.community_settings = frappe.get_single("Community Settings")
    except:
        context.community_settings = None
