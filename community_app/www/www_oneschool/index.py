# index.py
import frappe

def get_context(context):
    # Fetch the total income from the database
    total_donation = frappe.db.sql("""
        SELECT SUM(debit) - SUM(credit)
        FROM `tabGL Entry` 
        WHERE account = '4130 - Donations - OSI' 
        AND is_cancelled = 0
    """)[0][0] or 0

    # Convert to a positive value
    total_donation = abs(total_donation)

    # Pass the value to the template context
    context.total_donation = total_donation
    context.name = "Rose"

    context.banners = frappe.get_all(
        "One Hero Banner",
        filters={"is_active": 1},
        fields=["title", "subtitle", "image", "primary_button_label", 
                "primary_button_link", "show_video_button", "video_link"],
        order_by="display_order asc"
    )