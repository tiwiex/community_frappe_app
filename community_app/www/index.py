# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def get_context(context):
    context.title = "Home"
    
    # Get community settings
    try:
        context.community_settings = frappe.get_single("Community Settings")
    except:
        context.community_settings = None
    
    # Get statistics
    context.total_members = frappe.db.count("User", {"enabled": 1})
    context.total_meetings = frappe.db.count("Community Minutes")
    context.total_events = frappe.db.count("Community Event")
    context.total_news = frappe.db.count("Community News", {"status": "Published"})
    
    # Get latest news
    context.latest_news = frappe.get_all(
        "Community News",
        fields=["name", "title", "published_date", "excerpt", "author", "featured_image"],
        filters={"status": "Published"},
        order_by="published_date desc",
        limit=3
    )
    
    # Get upcoming events
    context.upcoming_events = frappe.get_all(
        "Community Event",
        fields=["name", "event_title", "event_date", "start_time", "location"],
        filters={"event_date": [">=", frappe.utils.today()]},
        order_by="event_date asc",
        limit=3
    )
