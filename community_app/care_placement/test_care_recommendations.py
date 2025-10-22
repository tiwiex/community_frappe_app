#!/usr/bin/env python3
"""
Test script for care recommendations API
"""

import frappe

def test_care_recommendations():
    """Test the care recommendations API"""
    
    try:
        # First, let's check if we have any care homes
        care_homes = frappe.get_all("Care Home", filters={"is_active": 1})
        print(f"Found {len(care_homes)} active care homes")
        
        # Check if we have any patients with ZIP codes
        patients = frappe.get_all("Care Patient Profile", 
                                 filters={"zip_code": ["!=", ""]},
                                 fields=["name", "patient_name", "zip_code", "city", "state"])
        print(f"Found {len(patients)} patients with ZIP codes")
        
        for patient in patients:
            print(f"Patient: {patient.patient_name} - ZIP: {patient.zip_code}")
        
        # Test the get_nearby_care_homes function directly
        if patients:
            test_patient = patients[0]
            print(f"\nTesting with patient: {test_patient.patient_name} (ZIP: {test_patient.zip_code})")
            
            from care_placement.care_placement.doctype.care_home.care_home import get_nearby_care_homes
            
            result = get_nearby_care_homes(
                patient_zip_code=test_patient.zip_code,
                radius_miles=25,
                care_level="Assisted Living",
                max_results=5
            )
            
            print(f"get_nearby_care_homes result: {result}")
            
            if result['success']:
                care_homes = result['message']['care_homes']
                print(f"Found {len(care_homes)} nearby care homes")
                for care_home in care_homes:
                    print(f"- {care_home['care_home_name']} ({care_home['distance_miles']} miles)")
        
        # Test the full recommendations API
        if patients:
            test_patient = patients[0]
            print(f"\nTesting full recommendations API with patient: {test_patient.name}")
            
            from care_placement.www.care_recommendations_api import get_care_recommendations
            
            result = get_care_recommendations(
                patient_id=test_patient.name,
                radius_miles=25,
                max_results=5
            )
            
            print(f"Full recommendations result: {result}")
            
    except Exception as e:
        print(f"Error in test: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_care_recommendations() 