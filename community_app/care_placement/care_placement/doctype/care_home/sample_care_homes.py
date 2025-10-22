import frappe
import json

def create_sample_care_homes():
    """Create sample care homes for testing the referral system"""
    
    sample_care_homes = [
        {
            "care_home_name": "Sunset Gardens Assisted Living",
            "facility_type": "Assisted Living",
            "address": "1234 Oak Street",
            "city": "Austin",
            "state": "TX",
            "zip_code": "78701",
            "phone": "(512) 555-0101",
            "email": "info@sunsetgardens.com",
            "website": "https://sunsetgardens.com",
            "contact_person": "Sarah Johnson",
            "capacity": 120,
            "current_occupancy": 95,
            "care_levels_offered": ["Independent", "Home Care", "Assisted Living"],
            "specialized_services": ["Memory Care", "Physical Therapy", "Medication Management"],
            "amenities": ["Garden", "Library", "Fitness Center", "Dining Room"],
            "monthly_rate_min": 3500,
            "monthly_rate_max": 5500,
            "accepts_medicare": 1,
            "accepts_medicaid": 1,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.5,
            "description": "Beautiful assisted living facility with extensive amenities and professional care staff.",
            "is_active": 1
        },
        {
            "care_home_name": "Maplewood Memory Care",
            "facility_type": "Memory Care",
            "address": "5678 Maple Avenue",
            "city": "Austin",
            "state": "TX",
            "zip_code": "78702",
            "phone": "(512) 555-0202",
            "email": "contact@maplewood.com",
            "website": "https://maplewood.com",
            "contact_person": "Dr. Michael Chen",
            "capacity": 80,
            "current_occupancy": 72,
            "care_levels_offered": ["Memory Care", "Skilled Nursing"],
            "specialized_services": ["Dementia Care", "Alzheimer's Support", "Behavioral Therapy"],
            "amenities": ["Secure Garden", "Activity Room", "Family Lounge", "Medical Center"],
            "monthly_rate_min": 4500,
            "monthly_rate_max": 6500,
            "accepts_medicare": 1,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.8,
            "description": "Specialized memory care facility with advanced dementia support programs.",
            "is_active": 1
        },
        {
            "care_home_name": "Riverside Nursing Home",
            "facility_type": "Skilled Nursing",
            "address": "9012 River Road",
            "city": "Austin",
            "state": "TX",
            "zip_code": "78703",
            "phone": "(512) 555-0303",
            "email": "info@riverside.com",
            "website": "https://riverside.com",
            "contact_person": "Nurse Patricia Williams",
            "capacity": 150,
            "current_occupancy": 120,
            "care_levels_offered": ["Skilled Nursing", "Rehabilitation"],
            "specialized_services": ["Physical Therapy", "Occupational Therapy", "Speech Therapy", "Wound Care"],
            "amenities": ["Rehabilitation Gym", "Medical Equipment", "24/7 Nursing", "Dining Hall"],
            "monthly_rate_min": 6000,
            "monthly_rate_max": 8500,
            "accepts_medicare": 1,
            "accepts_medicaid": 1,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.2,
            "description": "Full-service skilled nursing facility with comprehensive medical care.",
            "is_active": 1
        },
        {
            "care_home_name": "Golden Years Independent Living",
            "facility_type": "Independent Living",
            "address": "3456 Golden Lane",
            "city": "Austin",
            "state": "TX",
            "zip_code": "78704",
            "phone": "(512) 555-0404",
            "email": "hello@goldenyears.com",
            "website": "https://goldenyears.com",
            "contact_person": "Lisa Rodriguez",
            "capacity": 200,
            "current_occupancy": 180,
            "care_levels_offered": ["Independent"],
            "specialized_services": ["Wellness Programs", "Social Activities", "Transportation"],
            "amenities": ["Swimming Pool", "Golf Course", "Restaurant", "Movie Theater", "Fitness Center"],
            "monthly_rate_min": 2500,
            "monthly_rate_max": 4000,
            "accepts_medicare": 0,
            "accepts_medicaid": 0,
            "accepts_private_pay": 1,
            "accepts_insurance": 0,
            "rating": 4.6,
            "description": "Luxury independent living community with resort-style amenities.",
            "is_active": 1
        },
        {
            "care_home_name": "Compassionate Care Home",
            "facility_type": "Home Care",
            "address": "7890 Care Circle",
            "city": "Austin",
            "state": "TX",
            "zip_code": "78705",
            "phone": "(512) 555-0505",
            "email": "care@compassionate.com",
            "website": "https://compassionate.com",
            "contact_person": "Maria Garcia",
            "capacity": 50,
            "current_occupancy": 35,
            "care_levels_offered": ["Home Care", "Assisted Living"],
            "specialized_services": ["Personal Care", "Housekeeping", "Meal Preparation", "Companionship"],
            "amenities": ["Private Rooms", "Common Areas", "Kitchen", "Garden"],
            "monthly_rate_min": 2800,
            "monthly_rate_max": 4200,
            "accepts_medicare": 1,
            "accepts_medicaid": 1,
            "accepts_private_pay": 1,
            "accepts_insurance": 1,
            "rating": 4.4,
            "description": "Small, intimate care home providing personalized attention and family-like atmosphere.",
            "is_active": 1
        }
    ]
    
    created_count = 0
    for care_home_data in sample_care_homes:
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
    
    print(f"\nSuccessfully created {created_count} care homes!")
    return created_count

if __name__ == "__main__":
    create_sample_care_homes() 