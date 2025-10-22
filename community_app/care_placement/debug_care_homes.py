#!/usr/bin/env python3

import frappe
import math

def debug_care_homes():
    print("=== Debugging Care Home Matching ===")
    
    # Check the specific care home data
    try:
        golden_years = frappe.get_doc("Care Home", {"care_home_name": "Golden Years Independent Living"})
        print(f"Golden Years Data:")
        print(f"  Name: {golden_years.care_home_name}")
        print(f"  ZIP: {golden_years.zip_code}")
        print(f"  Active: {golden_years.is_active}")
        print(f"  Assisted Living: {golden_years.assisted_living}")
        print(f"  Memory Care: {golden_years.memory_care}")
        print(f"  Home Care: {golden_years.home_care}")
    except Exception as e:
        print(f"Error getting Golden Years data: {e}")
    
    # Test the API call directly
    print("\n=== Testing API Call ===")
    try:
        result = frappe.call("care_placement.care_placement.doctype.care_home.care_home.get_nearby_care_homes",
                            patient_zip_code="78704",
                            radius_miles=25,
                            care_level="Home_Care",
                            max_results=5)
        print(f"API Result: {result}")
    except Exception as e:
        print(f"Error calling API: {e}")
    
    # Test without care level filter
    print("\n=== Testing API Call (No Care Level Filter) ===")
    try:
        result_no_filter = frappe.call("care_placement.care_placement.doctype.care_home.care_home.get_nearby_care_homes",
                                       patient_zip_code="78704",
                                       radius_miles=25,
                                       max_results=5)
        print(f"API Result (no filter): {result_no_filter}")
    except Exception as e:
        print(f"Error calling API without filter: {e}")

if __name__ == "__main__":
    debug_care_homes() 