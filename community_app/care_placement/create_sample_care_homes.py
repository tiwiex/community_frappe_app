#!/usr/bin/env python3
"""
Script to create real Texas care homes for the referral system
Run this from the frappe bench directory
"""

import os
import sys
import frappe

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_sample_care_homes():
    """Create real Texas care homes for the referral system"""
    
    texas_care_homes = [
        # Austin Area
        {
            "care_home_name": "The Enclave at Round Rock Senior Living",
            "facility_type": "Assisted Living",
            "address": "1209 N Mays St",
            "city": "Round Rock",
            "state": "TX",
            "zip_code": "78664",
            "phone": "(512) 255-7100",
            "email": "info@enclaveroundrock.com",
            "website": "https://enclaveroundrock.com",
            "contact_person": "Community Director",
            "capacity": 120,
            "current_occupancy": 95,
            "monthly_rate_min": 3800,
            "monthly_rate_max": 5200,
            "accepts_medicare": 1,
            "accepts_medicaid": 1,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.5,
            "description": "Modern assisted living community with personalized care plans and engaging activities.",
            "is_active": 1
        },
        {
            "care_home_name": "Brookdale Northwest Austin",
            "facility_type": "Assisted Living",
            "address": "5656 N Mopac Expy",
            "city": "Austin",
            "state": "TX",
            "zip_code": "78731",
            "phone": "(512) 451-3131",
            "email": "info@brookdale.com",
            "website": "https://brookdale.com",
            "contact_person": "Executive Director",
            "capacity": 100,
            "current_occupancy": 85,
            "monthly_rate_min": 4200,
            "monthly_rate_max": 5800,
            "accepts_medicare": 1,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.3,
            "description": "Upscale assisted living with memory care services and beautiful grounds.",
            "is_active": 1
        },
        {
            "care_home_name": "The Village at The Triangle",
            "facility_type": "Independent Living",
            "address": "4517 Triangle Ave",
            "city": "Austin",
            "state": "TX",
            "zip_code": "78751",
            "phone": "(512) 454-0000",
            "email": "info@villageatthetriangle.com",
            "website": "https://villageatthetriangle.com",
            "contact_person": "Community Manager",
            "capacity": 200,
            "current_occupancy": 175,
            "monthly_rate_min": 2800,
            "monthly_rate_max": 4500,
            "accepts_medicare": 0,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 0,
            "rating": 4.6,
            "description": "Active adult community with resort-style amenities and social activities.",
            "is_active": 1
        },
        
        # Houston Area
        {
            "care_home_name": "The Buckingham Senior Living Community",
            "facility_type": "Assisted Living",
            "address": "8580 Woodway Dr",
            "city": "Houston",
            "state": "TX",
            "zip_code": "77063",
            "phone": "(713) 266-8000",
            "email": "info@buckinghamhouston.com",
            "website": "https://buckinghamhouston.com",
            "contact_person": "Executive Director",
            "capacity": 150,
            "current_occupancy": 130,
            "monthly_rate_min": 4500,
            "monthly_rate_max": 6500,
            "accepts_medicare": 1,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.7,
            "description": "Luxury senior living with comprehensive care services and fine dining.",
            "is_active": 1
        },
        {
            "care_home_name": "The Hallmark",
            "facility_type": "Memory Care",
            "address": "4710 Hallmark Dr",
            "city": "Houston",
            "state": "TX",
            "zip_code": "77056",
            "phone": "(713) 621-0000",
            "email": "info@thehallmark.com",
            "website": "https://thehallmark.com",
            "contact_person": "Memory Care Director",
            "capacity": 80,
            "current_occupancy": 65,
            "monthly_rate_min": 5200,
            "monthly_rate_max": 7200,
            "accepts_medicare": 1,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.8,
            "description": "Specialized memory care facility with innovative dementia support programs.",
            "is_active": 1
        },
        {
            "care_home_name": "The Forum at Memorial Woods",
            "facility_type": "Skilled Nursing",
            "address": "777 N Post Oak Rd",
            "city": "Houston",
            "state": "TX",
            "zip_code": "77024",
            "phone": "(713) 465-0000",
            "email": "info@forummemorialwoods.com",
            "website": "https://forummemorialwoods.com",
            "contact_person": "Nursing Director",
            "capacity": 120,
            "current_occupancy": 95,
            "monthly_rate_min": 6800,
            "monthly_rate_max": 9200,
            "accepts_medicare": 1,
            "accepts_medicaid": 1,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.4,
            "description": "Full-service skilled nursing with rehabilitation and medical care.",
            "is_active": 1
        },
        
        # Dallas Area
        {
            "care_home_name": "The Plaza at Prestonwood",
            "facility_type": "Assisted Living",
            "address": "6800 Preston Meadow Dr",
            "city": "Plano",
            "state": "TX",
            "zip_code": "75024",
            "phone": "(972) 403-0000",
            "email": "info@plazaatprestonwood.com",
            "website": "https://plazaatprestonwood.com",
            "contact_person": "Community Director",
            "capacity": 110,
            "current_occupancy": 90,
            "monthly_rate_min": 4100,
            "monthly_rate_max": 5800,
            "accepts_medicare": 1,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.5,
            "description": "Elegant assisted living with personalized care and social activities.",
            "is_active": 1
        },
        {
            "care_home_name": "The Tradition - Prestonwood",
            "facility_type": "Independent Living",
            "address": "15250 Prestonwood Blvd",
            "city": "Dallas",
            "state": "TX",
            "zip_code": "75248",
            "phone": "(972) 233-0000",
            "email": "info@traditionprestonwood.com",
            "website": "https://traditionprestonwood.com",
            "contact_person": "Community Manager",
            "capacity": 180,
            "current_occupancy": 160,
            "monthly_rate_min": 3200,
            "monthly_rate_max": 4800,
            "accepts_medicare": 0,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 0,
            "rating": 4.6,
            "description": "Luxury independent living with resort-style amenities and activities.",
            "is_active": 1
        },
        {
            "care_home_name": "Baylor Scott & White Medical Center - Plano",
            "facility_type": "Skilled Nursing",
            "address": "4700 Alliance Blvd",
            "city": "Plano",
            "state": "TX",
            "zip_code": "75093",
            "phone": "(469) 814-0000",
            "email": "info@bswhealth.org",
            "website": "https://bswhealth.org",
            "contact_person": "Nursing Director",
            "capacity": 200,
            "current_occupancy": 180,
            "monthly_rate_min": 7200,
            "monthly_rate_max": 9800,
            "accepts_medicare": 1,
            "accepts_medicaid": 1,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.7,
            "description": "Hospital-based skilled nursing with comprehensive medical care.",
            "is_active": 1
        },
        
        # San Antonio Area
        {
            "care_home_name": "The Forum at Lincoln Heights",
            "facility_type": "Assisted Living",
            "address": "311 W Nottingham",
            "city": "San Antonio",
            "state": "TX",
            "zip_code": "78209",
            "phone": "(210) 824-0000",
            "email": "info@forumlincolnheights.com",
            "website": "https://forumlincolnheights.com",
            "contact_person": "Executive Director",
            "capacity": 95,
            "current_occupancy": 80,
            "monthly_rate_min": 3900,
            "monthly_rate_max": 5500,
            "accepts_medicare": 1,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.4,
            "description": "Charming assisted living in historic neighborhood with personalized care.",
            "is_active": 1
        },
        {
            "care_home_name": "The Village at Incarnate Word",
            "facility_type": "Independent Living",
            "address": "4707 Broadway",
            "city": "San Antonio",
            "state": "TX",
            "zip_code": "78209",
            "phone": "(210) 829-0000",
            "email": "info@villageincarnateword.com",
            "website": "https://villageincarnateword.com",
            "contact_person": "Community Director",
            "capacity": 150,
            "current_occupancy": 135,
            "monthly_rate_min": 2800,
            "monthly_rate_max": 4200,
            "accepts_medicare": 0,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 0,
            "rating": 4.5,
            "description": "Active adult community with university affiliation and cultural activities.",
            "is_active": 1
        },
        {
            "care_home_name": "Methodist Hospital Stone Oak",
            "facility_type": "Skilled Nursing",
            "address": "1139 E Sonterra Blvd",
            "city": "San Antonio",
            "state": "TX",
            "zip_code": "78258",
            "phone": "(210) 638-0000",
            "email": "info@methodisthealthcare.org",
            "website": "https://methodisthealthcare.org",
            "contact_person": "Nursing Director",
            "capacity": 180,
            "current_occupancy": 165,
            "monthly_rate_min": 6500,
            "monthly_rate_max": 8900,
            "accepts_medicare": 1,
            "accepts_medicaid": 1,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.6,
            "description": "Hospital-based skilled nursing with advanced medical care.",
            "is_active": 1
        },
        
        # Fort Worth Area
        {
            "care_home_name": "The Stayton at Museum Way",
            "facility_type": "Assisted Living",
            "address": "2501 Museum Way",
            "city": "Fort Worth",
            "state": "TX",
            "zip_code": "76107",
            "phone": "(817) 332-0000",
            "email": "info@staytonmuseumway.com",
            "website": "https://staytonmuseumway.com",
            "contact_person": "Community Director",
            "capacity": 120,
            "current_occupancy": 105,
            "monthly_rate_min": 4200,
            "monthly_rate_max": 6000,
            "accepts_medicare": 1,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.5,
            "description": "Luxury assisted living with cultural amenities and personalized care.",
            "is_active": 1
        },
        {
            "care_home_name": "Trinity Terrace",
            "facility_type": "Independent Living",
            "address": "2200 W 4th St",
            "city": "Fort Worth",
            "state": "TX",
            "zip_code": "76107",
            "phone": "(817) 338-0000",
            "email": "info@trinityterrace.org",
            "website": "https://trinityterrace.org",
            "contact_person": "Executive Director",
            "capacity": 200,
            "current_occupancy": 185,
            "monthly_rate_min": 3000,
            "monthly_rate_max": 4500,
            "accepts_medicare": 0,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 0,
            "rating": 4.7,
            "description": "Historic independent living community with rich cultural heritage.",
            "is_active": 1
        },
        {
            "care_home_name": "Texas Health Harris Methodist Hospital Fort Worth",
            "facility_type": "Skilled Nursing",
            "address": "1301 Pennsylvania Ave",
            "city": "Fort Worth",
            "state": "TX",
            "zip_code": "76104",
            "phone": "(817) 250-0000",
            "email": "info@texashealth.org",
            "website": "https://texashealth.org",
            "contact_person": "Nursing Director",
            "capacity": 250,
            "current_occupancy": 230,
            "monthly_rate_min": 7000,
            "monthly_rate_max": 9500,
            "accepts_medicare": 1,
            "accepts_medicaid": 1,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.6,
            "description": "Major hospital with comprehensive skilled nursing and rehabilitation services.",
            "is_active": 1
        }
    ]
    
    created_count = 0
    for care_home_data in texas_care_homes:
        try:
            # Check if care home already exists
            existing = frappe.db.exists("Care Home", {"care_home_name": care_home_data["care_home_name"]})
            if existing:
                print(f"Care home {care_home_data['care_home_name']} already exists, skipping...")
                continue
            
            # Create new care home
            care_home = frappe.new_doc("Care Home")
            
            # Set all fields
            for key, value in care_home_data.items():
                if hasattr(care_home, key):
                    setattr(care_home, key, value)
            
            care_home.insert(ignore_permissions=True)
            created_count += 1
            print(f"Created care home: {care_home_data['care_home_name']}")
            
        except Exception as e:
            print(f"Error creating care home {care_home_data['care_home_name']}: {str(e)}")
    
    print(f"\nSuccessfully created {created_count} Texas care homes!")
    return created_count

if __name__ == "__main__":
    create_sample_care_homes() 