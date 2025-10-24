#!/usr/bin/env python3
"""
Script to check current DocTypes
"""

import frappe

def check_current_doctypes():
    """Check what DocTypes are currently installed"""
    
    print("Checking current DocTypes in Community App...")
    
    # Get all DocTypes in the database
    all_doctypes = frappe.db.sql("""
        SELECT name, module FROM `tabDocType` 
        WHERE module = 'Community App'
        ORDER BY name
    """, as_dict=True)
    
    print(f"Found {len(all_doctypes)} DocTypes in Community App module:")
    for doctype in all_doctypes:
        print(f"  - {doctype.name}")
    
    # Check if specific DocTypes exist
    specific_doctypes = [
        "Community Event RSVP",
        "Community Meetings", 
        "Community Location",
        "Community Meeting Attachment",
        "Community Event",
        "Community Settings"
    ]
    
    print(f"\nChecking for specific DocTypes:")
    for doctype_name in specific_doctypes:
        exists = frappe.db.exists("DocType", doctype_name)
        status = "✓" if exists else "✗"
        print(f"  {status} {doctype_name}")
    
    return len(all_doctypes)
