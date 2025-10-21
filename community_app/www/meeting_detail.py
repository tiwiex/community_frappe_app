# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def get_context(context):
    # Get meeting name from URL
    meeting_name = frappe.form_dict.name
    
    if not meeting_name:
        frappe.throw(_("Meeting not found"), frappe.DoesNotExistError)
    
    # Get meeting details
    try:
        meeting = frappe.get_doc("Community Minutes of Meeting", meeting_name)
        context.meeting = meeting
        context.title = meeting.meeting_title
    except frappe.DoesNotExistError:
        frappe.throw(_("Meeting not found"), frappe.DoesNotExistError)
    
    # Get related meetings (same type)
    context.related_meetings = frappe.get_all(
        "Community Minutes of Meeting",
        fields=[
            "name", "meeting_title", "meeting_date", "meeting_type", "status"
        ],
        filters={
            "meeting_type": meeting.meeting_type,
            "name": ["!=", meeting_name]
        },
        order_by="meeting_date desc",
        limit=5
    )
    
    # Get community settings
    try:
        context.community_settings = frappe.get_single("Community Settings")
    except:
        context.community_settings = None
