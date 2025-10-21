#!/usr/bin/env python3
"""
Script to import sample donor agency data into Frappe
Run this script from the Frappe bench directory
"""

import frappe
import csv
import os
from frappe.utils import today, add_days

def import_donor_agencies():
    """Import sample donor agency data from CSV file"""
    
    # Get the current directory (should be the doctype directory)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    csv_file = os.path.join(current_dir, 'sample_donor_agencies.csv')
    
    if not os.path.exists(csv_file):
        print(f"CSV file not found: {csv_file}")
        return
    
    print("Starting import of donor agencies...")
    
    with open(csv_file, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            try:
                # Create new donor agency document
                donor_agency = frappe.new_doc("One Donor Agency")
                
                # Map CSV fields to doctype fields
                donor_agency.agency_name = row['agency_name']
                donor_agency.agency_type = row['agency_type']
                donor_agency.contact_person = row['contact_person']
                donor_agency.designation = row['designation']
                donor_agency.phone = row['phone']
                donor_agency.email = row['email']
                donor_agency.website = row['website']
                donor_agency.address = row['address']
                donor_agency.city = row['city']
                donor_agency.state = row['state']
                donor_agency.country = row['country']
                
                # Handle funding focus (comma-separated values)
                if row['funding_focus']:
                    funding_focus = [focus.strip() for focus in row['funding_focus'].split(',')]
                    donor_agency.funding_focus = funding_focus
                
                donor_agency.funding_range = row['funding_range']
                donor_agency.currency = row['currency']
                donor_agency.application_process = row['application_process']
                donor_agency.requirements = row['requirements']
                donor_agency.deadlines = row['deadlines']
                donor_agency.description = row['description']
                donor_agency.partnership_history = row['partnership_history']
                donor_agency.success_stories = row['success_stories']
                donor_agency.notes = row['notes']
                donor_agency.status = row['status']
                donor_agency.priority = row['priority']
                
                # Handle dates
                if row['last_contact_date']:
                    donor_agency.last_contact_date = row['last_contact_date']
                if row['next_follow_up']:
                    donor_agency.next_follow_up = row['next_follow_up']
                
                # Handle boolean field
                donor_agency.is_featured = 1 if row['is_featured'] == '1' else 0
                
                # Save the document
                donor_agency.insert()
                print(f"✓ Imported: {donor_agency.agency_name}")
                
            except Exception as e:
                print(f"✗ Error importing {row['agency_name']}: {str(e)}")
                continue
    
    print("Import completed!")

def import_global_donors():
    """Import global donor agencies from additional CSV file"""
    
    # Get the current directory (should be the doctype directory)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    csv_file = os.path.join(current_dir, 'additional_global_donors.csv')
    
    if not os.path.exists(csv_file):
        print(f"CSV file not found: {csv_file}")
        return
    
    print("Starting import of global donor agencies...")
    
    with open(csv_file, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            try:
                # Check if agency already exists
                if frappe.db.exists("One Donor Agency", row['agency_name']):
                    print(f"⚠️  {row['agency_name']} already exists, skipping...")
                    continue
                
                # Create new donor agency document
                donor_agency = frappe.new_doc("One Donor Agency")
                
                # Map CSV fields to doctype fields
                donor_agency.agency_name = row['agency_name']
                donor_agency.agency_type = row['agency_type']
                donor_agency.contact_person = row['contact_person']
                donor_agency.designation = row['designation']
                donor_agency.phone = row['phone']
                donor_agency.email = row['email']
                donor_agency.website = row['website']
                donor_agency.address = row['address']
                donor_agency.city = row['city']
                donor_agency.state = row['state']
                donor_agency.country = row['country']
                
                # Handle funding focus (comma-separated values)
                if row['funding_focus']:
                    funding_focus = [focus.strip() for focus in row['funding_focus'].split(',')]
                    donor_agency.funding_focus = funding_focus
                
                donor_agency.funding_range = row['funding_range']
                donor_agency.currency = row['currency']
                donor_agency.application_process = row['application_process']
                donor_agency.requirements = row['requirements']
                donor_agency.deadlines = row['deadlines']
                donor_agency.description = row['description']
                donor_agency.partnership_history = row['partnership_history']
                donor_agency.success_stories = row['success_stories']
                donor_agency.notes = row['notes']
                donor_agency.status = row['status']
                donor_agency.priority = row['priority']
                
                # Handle dates
                if row['last_contact_date']:
                    donor_agency.last_contact_date = row['last_contact_date']
                if row['next_follow_up']:
                    donor_agency.next_follow_up = row['next_follow_up']
                
                # Handle boolean field
                donor_agency.is_featured = 1 if row['is_featured'] == '1' else 0
                
                # Save the document
                donor_agency.insert()
                print(f"✓ Imported: {donor_agency.agency_name}")
                
            except Exception as e:
                print(f"✗ Error importing {row['agency_name']}: {str(e)}")
                continue
    
    print("Global donors import completed!")

def create_sample_data():
    """Create sample donor agency data programmatically"""
    
    sample_agencies = [
        {
            "agency_name": "UNESCO Nigeria",
            "agency_type": "International NGO",
            "contact_person": "Dr. Ydo Yao",
            "designation": "Representative",
            "phone": "+234 803 123 4567",
            "email": "y.yao@unesco.org",
            "website": "https://www.unesco.org",
            "address": "Plot 617/618 Central Area District",
            "city": "Abuja",
            "state": "FCT",
            "country": "Nigeria",
            "funding_focus": ["Education", "Teacher Training", "Infrastructure"],
            "funding_range": "₦5,000,000 - ₦10,000,000",
            "currency": "USD (US Dollar)",
            "application_process": "Submit concept note, full proposal, budget, timeline",
            "requirements": "Registered NGO, proven track record, education focus",
            "deadlines": "Quarterly deadlines",
            "description": "UNESCO supports education projects in Nigeria through various funding mechanisms",
            "partnership_history": "Previous partnership with 5 Nigerian NGOs on education projects",
            "success_stories": "Successfully funded 20 school infrastructure projects",
            "notes": "High priority for education projects",
            "status": "Active",
            "priority": "High",
            "is_featured": 1
        },
        {
            "agency_name": "UNICEF Nigeria",
            "agency_type": "International NGO",
            "contact_person": "Peter Hawkins",
            "designation": "Representative",
            "phone": "+234 803 456 7890",
            "email": "peter.hawkins@unicef.org",
            "website": "https://www.unicef.org",
            "address": "UN House, Plot 617/618 Central Area District",
            "city": "Abuja",
            "state": "FCT",
            "country": "Nigeria",
            "funding_focus": ["Education", "Student Support", "Teacher Training", "Health"],
            "funding_range": "₦1,000,000 - ₦5,000,000",
            "currency": "USD (US Dollar)",
            "application_process": "Submit proposal through online portal",
            "requirements": "Registered NGO, child protection policies, education focus",
            "deadlines": "Monthly deadlines",
            "description": "UNICEF focuses on children's education and development",
            "partnership_history": "Long-standing partnership with Nigerian education sector",
            "success_stories": "Funded 50+ schools across Nigeria",
            "notes": "Excellent track record with children's programs",
            "status": "Active",
            "priority": "High",
            "is_featured": 1
        },
        {
            "agency_name": "World Bank Nigeria",
            "agency_type": "International NGO",
            "contact_person": "Shubham Chaudhuri",
            "designation": "Country Director",
            "phone": "+234 803 789 0123",
            "email": "schaudhuri@worldbank.org",
            "website": "https://www.worldbank.org",
            "address": "Plot 617/618 Central Area District",
            "city": "Abuja",
            "state": "FCT",
            "country": "Nigeria",
            "funding_focus": ["Education", "Infrastructure", "Teacher Training", "Technology"],
            "funding_range": "Above ₦10,000,000",
            "currency": "USD (US Dollar)",
            "application_process": "Submit through World Bank procurement system",
            "requirements": "Registered organization, financial capacity, project management",
            "deadlines": "Annual deadlines",
            "description": "World Bank supports large-scale education infrastructure projects",
            "partnership_history": "Previous funding for education sector reform",
            "success_stories": "Funded major education infrastructure projects",
            "notes": "Large-scale projects only",
            "status": "Active",
            "priority": "High",
            "is_featured": 1
        }
    ]
    
    print("Creating sample donor agencies...")
    
    for agency_data in sample_agencies:
        try:
            # Check if agency already exists
            if frappe.db.exists("One Donor Agency", agency_data["agency_name"]):
                print(f"⚠️  {agency_data['agency_name']} already exists, skipping...")
                continue
            
            # Create new donor agency document
            donor_agency = frappe.new_doc("One Donor Agency")
            
            # Set all fields
            for field, value in agency_data.items():
                if hasattr(donor_agency, field):
                    setattr(donor_agency, field, value)
            
            # Set dates
            donor_agency.last_contact_date = today()
            donor_agency.next_follow_up = add_days(today(), 30)
            
            # Save the document
            donor_agency.insert()
            print(f"✓ Created: {donor_agency.agency_name}")
            
        except Exception as e:
            print(f"✗ Error creating {agency_data['agency_name']}: {str(e)}")
            continue
    
    print("Sample data creation completed!")

if __name__ == "__main__":
    # Initialize Frappe
    frappe.init(site="one_app.localhost")
    frappe.connect()
    
    # Create sample data
    create_sample_data()
    
    # Close connection
    frappe.destroy()
