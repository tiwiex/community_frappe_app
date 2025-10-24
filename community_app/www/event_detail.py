# -*- coding: utf-8 -*-

import frappe
from frappe import _

def get_context(context):
    event_name = frappe.form_dict.get('name')
    if not event_name:
        frappe.throw(_("Event name is required"), frappe.PageDoesNotExistError)

    try:
        event = frappe.get_doc("Community Event", event_name)
        context.event = event
        context.title = event.event_title
    except frappe.DoesNotExistError:
        frappe.throw(_("Event not found"), frappe.PageDoesNotExistError)

    # Fetch related events (excluding the current one)
    context.related_events = frappe.get_all(
        "Community Event",
        filters={
            "name": ["!=", event_name],
            "event_date": [">=", frappe.utils.getdate(frappe.utils.today())]
        },
        fields=["name", "event_title", "event_date", "start_time", "location"],
        order_by="event_date asc",
        limit=3
    )

    # Get community settings
    try:
        context.community_settings = frappe.get_single("Community Settings")
    except:
        context.community_settings = None
