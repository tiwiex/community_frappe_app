#!/usr/bin/env python3

import frappe

def create_houston_care_homes():
    """Create care homes in Houston and Sugar Land area"""
    
    houston_care_homes = [
        {
            'care_home_name': 'Memorial Hermann TIRR Continuing Care',
            'address': '1635 North Loop West',
            'city': 'Houston',
            'state': 'TX',
            'zip_code': '77008',
            'phone': '(713) 797-7000',
            'email': 'info@memorialhermann.org',
            'website': 'https://memorialhermann.org',
            'contact_person': 'Sarah Johnson',
            'capacity': 120,
            'current_occupancy': 85,
            'monthly_rate_min': 3500,
            'monthly_rate_max': 8500,
            'accepts_medicare': 1,
            'accepts_medicaid': 1,
            'accepts_private_pay': 1,
            'accepts_insurance': 1,
            'rating': 4.5,
            'description': 'Full-service continuing care retirement community with medical center affiliation',
            'assisted_living': 1,
            'memory_care': 1,
            'skilled_nursing': 1,
            'independent_living': 1,
            'home_care': 0,
            'continuing_care': 1,
            'residential_care': 0,
            'is_active': 1
        },
        {
            'care_home_name': 'The Village at Memorial',
            'address': '12001 Memorial Drive',
            'city': 'Houston',
            'state': 'TX',
            'zip_code': '77024',
            'phone': '(713) 465-8100',
            'email': 'info@villagememorial.com',
            'website': 'https://villagememorial.com',
            'contact_person': 'Michael Rodriguez',
            'capacity': 150,
            'current_occupancy': 132,
            'monthly_rate_min': 4200,
            'monthly_rate_max': 9800,
            'accepts_medicare': 1,
            'accepts_medicaid': 0,
            'accepts_private_pay': 1,
            'accepts_insurance': 1,
            'rating': 4.8,
            'description': 'Luxury senior living in the heart of Memorial area',
            'assisted_living': 1,
            'memory_care': 1,
            'skilled_nursing': 0,
            'independent_living': 1,
            'home_care': 1,
            'continuing_care': 1,
            'residential_care': 0,
            'is_active': 1
        },
        {
            'care_home_name': 'Galleria Senior Living',
            'address': '4410 Post Oak Parkway',
            'city': 'Houston',
            'state': 'TX',
            'zip_code': '77056',
            'phone': '(713) 621-8989',
            'email': 'admin@galleriasenior.com',
            'website': 'https://galleriasenior.com',
            'contact_person': 'Jennifer Chen',
            'capacity': 200,
            'current_occupancy': 178,
            'monthly_rate_min': 5000,
            'monthly_rate_max': 12000,
            'accepts_medicare': 1,
            'accepts_medicaid': 0,
            'accepts_private_pay': 1,
            'accepts_insurance': 1,
            'rating': 4.7,
            'description': 'Premium assisted living near the Galleria shopping district',
            'assisted_living': 1,
            'memory_care': 1,
            'skilled_nursing': 1,
            'independent_living': 1,
            'home_care': 0,
            'continuing_care': 0,
            'residential_care': 1,
            'is_active': 1
        },
        {
            'care_home_name': 'Medical Center Memory Care',
            'address': '7900 Fannin Street',
            'city': 'Houston',
            'state': 'TX',
            'zip_code': '77030',
            'phone': '(713) 794-4000',
            'email': 'care@medcentermc.com',
            'website': 'https://medcentermc.com',
            'contact_person': 'Dr. Patricia Williams',
            'capacity': 80,
            'current_occupancy': 72,
            'monthly_rate_min': 4800,
            'monthly_rate_max': 8200,
            'accepts_medicare': 1,
            'accepts_medicaid': 1,
            'accepts_private_pay': 1,
            'accepts_insurance': 1,
            'rating': 4.9,
            'description': 'Specialized memory care facility near Texas Medical Center',
            'assisted_living': 0,
            'memory_care': 1,
            'skilled_nursing': 1,
            'independent_living': 0,
            'home_care': 1,
            'continuing_care': 0,
            'residential_care': 1,
            'is_active': 1
        },
        {
            'care_home_name': 'Sugar Land Manor',
            'address': '16819 Southwest Freeway',
            'city': 'Sugar Land',
            'state': 'TX',
            'zip_code': '77479',
            'phone': '(281) 240-1000',
            'email': 'info@sugarlandmanor.com',
            'website': 'https://sugarlandmanor.com',
            'contact_person': 'Robert Kim',
            'capacity': 160,
            'current_occupancy': 142,
            'monthly_rate_min': 3800,
            'monthly_rate_max': 7500,
            'accepts_medicare': 1,
            'accepts_medicaid': 1,
            'accepts_private_pay': 1,
            'accepts_insurance': 1,
            'rating': 4.4,
            'description': 'Family-owned senior community in Sugar Land',
            'assisted_living': 1,
            'memory_care': 1,
            'skilled_nursing': 1,
            'independent_living': 1,
            'home_care': 1,
            'continuing_care': 1,
            'residential_care': 0,
            'is_active': 1
        },
        {
            'care_home_name': 'Sweetwater Senior Living',
            'address': '1200 Highway 6',
            'city': 'Sugar Land',
            'state': 'TX',
            'zip_code': '77478',
            'phone': '(281) 565-7800',
            'email': 'admin@sweetwatersenior.com',
            'website': 'https://sweetwatersenior.com',
            'contact_person': 'Maria Gonzalez',
            'capacity': 140,
            'current_occupancy': 118,
            'monthly_rate_min': 3200,
            'monthly_rate_max': 6800,
            'accepts_medicare': 1,
            'accepts_medicaid': 1,
            'accepts_private_pay': 1,
            'accepts_insurance': 1,
            'rating': 4.2,
            'description': 'Affordable senior living with personalized care plans',
            'assisted_living': 1,
            'memory_care': 0,
            'skilled_nursing': 1,
            'independent_living': 1,
            'home_care': 1,
            'continuing_care': 0,
            'residential_care': 1,
            'is_active': 1
        },
        {
            'care_home_name': 'Westside Healthcare Center',
            'address': '12000 Westheimer Road',
            'city': 'Houston',
            'state': 'TX',
            'zip_code': '77063',
            'phone': '(713) 781-9200',
            'email': 'contact@westsidehc.com',
            'website': 'https://westsidehc.com',
            'contact_person': 'James Thompson',
            'capacity': 100,
            'current_occupancy': 88,
            'monthly_rate_min': 2800,
            'monthly_rate_max': 5500,
            'accepts_medicare': 1,
            'accepts_medicaid': 1,
            'accepts_private_pay': 1,
            'accepts_insurance': 1,
            'rating': 4.0,
            'description': 'Community-focused care center on Houston\'s west side',
            'assisted_living': 1,
            'memory_care': 1,
            'skilled_nursing': 1,
            'independent_living': 0,
            'home_care': 1,
            'continuing_care': 0,
            'residential_care': 1,
            'is_active': 1
        },
        {
            'care_home_name': 'River Oaks Residential Care',
            'address': '2020 River Oaks Boulevard',
            'city': 'Houston',
            'state': 'TX',
            'zip_code': '77019',
            'phone': '(713) 520-8000',
            'email': 'info@riveroakscare.com',
            'website': 'https://riveroakscare.com',
            'contact_person': 'Elizabeth Davis',
            'capacity': 60,
            'current_occupancy': 55,
            'monthly_rate_min': 6000,
            'monthly_rate_max': 15000,
            'accepts_medicare': 0,
            'accepts_medicaid': 0,
            'accepts_private_pay': 1,
            'accepts_insurance': 1,
            'rating': 4.9,
            'description': 'Exclusive boutique care facility in prestigious River Oaks',
            'assisted_living': 1,
            'memory_care': 1,
            'skilled_nursing': 0,
            'independent_living': 1,
            'home_care': 1,
            'continuing_care': 1,
            'residential_care': 1,
            'is_active': 1
        }
    ]
    
    print(f"Creating {len(houston_care_homes)} Houston/Sugar Land area care homes...")
    
    for care_home_data in houston_care_homes:
        try:
            # Check if care home already exists
            existing = frappe.get_all("Care Home", 
                                    filters={"care_home_name": care_home_data['care_home_name']},
                                    limit=1)
            
            if existing:
                print(f"✓ {care_home_data['care_home_name']} already exists, skipping...")
                continue
            
            # Create new care home
            care_home = frappe.new_doc("Care Home")
            
            for field, value in care_home_data.items():
                setattr(care_home, field, value)
            
            care_home.insert()
            frappe.db.commit()
            
            print(f"✓ Created: {care_home_data['care_home_name']} in {care_home_data['city']}, {care_home_data['zip_code']}")
            
        except Exception as e:
            print(f"✗ Error creating {care_home_data['care_home_name']}: {str(e)}")
            frappe.db.rollback()
    
    print("Finished creating Houston/Sugar Land care homes!")

if __name__ == "__main__":
    create_houston_care_homes() 