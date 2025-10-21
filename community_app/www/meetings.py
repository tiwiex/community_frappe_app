# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def get_context(context):
    context.title = "Community Meetings"
    context.meetings = frappe.get_all(
        "Community Minutes of Meeting",
        fields=[
            "name", "meeting_title", "meeting_date", "meeting_time", 
            "meeting_location", "meeting_type", "status", "total_attendees", 
            "presiding_officer", "secretary"
        ],
        order_by="meeting_date desc"
    )
    
    # Get upcoming meetings
    context.upcoming_meetings = frappe.get_all(
        "Community Minutes of Meeting",
        fields=[
            "name", "meeting_title", "meeting_date", "meeting_time", 
            "meeting_location", "meeting_type"
        ],
        filters={"meeting_date": [">=", frappe.utils.today()]},
        order_by="meeting_date asc",
        limit=5
    )
    
    # Get meeting statistics
    context.total_meetings = frappe.db.count("Community Minutes of Meeting")
    context.published_meetings = frappe.db.count("Community Minutes of Meeting", {"status": "Published"})
    context.upcoming_count = frappe.db.count("Community Minutes of Meeting", {"meeting_date": [">=", frappe.utils.today()]})
    context.open_action_items = frappe.db.count("Community Action Item", {"status": "Open"})
    
    # Get community settings
    try:
        context.community_settings = frappe.get_single("Community Settings")
    except:
        context.community_settings = None
