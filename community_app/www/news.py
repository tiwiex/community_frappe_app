# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def get_context(context):
    context.title = "Community News"
    context.news = frappe.get_all(
        "Community News",
        fields=[
            "name", "title", "published_date", "category", "status", 
            "excerpt", "author", "featured"
        ],
        filters={"status": "Published"},
        order_by="published_date desc"
    )
    
    # Get featured news
    context.featured_news = frappe.get_all(
        "Community News",
        fields=[
            "name", "title", "published_date", "category", 
            "excerpt", "author", "content"
        ],
        filters={"featured": 1, "status": "Published"},
        order_by="published_date desc",
        limit=3
    )
    
    # Get latest news
    context.latest_news = frappe.get_all(
        "Community News",
        fields=[
            "name", "title", "published_date", "category", 
            "excerpt", "author"
        ],
        filters={"status": "Published"},
        order_by="published_date desc",
        limit=6
    )
    
    # Get news statistics
    context.total_news = frappe.db.count("Community News", {"status": "Published"})
    context.featured_count = frappe.db.count("Community News", {"featured": 1, "status": "Published"})
    
    # Get community settings
    try:
        context.community_settings = frappe.get_single("Community Settings")
    except:
        context.community_settings = None