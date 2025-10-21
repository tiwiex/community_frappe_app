#!/usr/bin/env python3
"""
Script to check the count of donor agencies
"""

import frappe

def check_donor_agencies():
    """Check how many donor agencies we have"""
    try:
        agencies = frappe.get_all("One Donor Agency", fields=["name", "agency_name", "agency_type", "status"])
        print(f"Total donor agencies: {len(agencies)}")
        print("\nDonor Agencies:")
        for agency in agencies:
            print(f"- {agency.agency_name} ({agency.agency_type}) - {agency.status}")
        return len(agencies)
    except Exception as e:
        print(f"Error: {e}")
        return 0

if __name__ == "__main__":
    # Initialize Frappe
    frappe.init(site="oneschool.org.ng")
    frappe.connect()
    
    # Check count
    count = check_donor_agencies()
    
    # Close connection
    frappe.destroy()
