# Copyright (c) 2024, One School Initiative and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import today, add_days, get_datetime
import json


class OneDonorAgencyCorrespondence(Document):
    def validate(self):
        """Validate the correspondence record"""
        self.validate_email()
        self.validate_follow_up()
        self.set_title()
        
    def validate_email(self):
        """Validate email format if provided"""
        if self.email and "@" not in self.email:
            frappe.throw("Please enter a valid email address")
    
    def validate_follow_up(self):
        """Validate follow-up date"""
        if self.requires_follow_up and not self.follow_up_date:
            frappe.throw("Follow-up date is required when 'Requires Follow-up' is checked")
        
        if self.follow_up_date and self.follow_up_date < today():
            frappe.msgprint("Warning: Follow-up date is in the past")
    
    def set_title(self):
        """Set the title for the document"""
        if self.subject:
            self.title = f"{self.donor_agency} - {self.subject}"
    
    def before_save(self):
        """Actions to perform before saving"""
        self.update_donor_agency_contact()
        self.create_follow_up_task()
    
    def update_donor_agency_contact(self):
        """Update last contact date in donor agency"""
        if self.donor_agency and self.direction == "Outgoing":
            try:
                donor_agency = frappe.get_doc("One Donor Agency", self.donor_agency)
                donor_agency.last_contact_date = today()
                donor_agency.save()
            except Exception as e:
                frappe.log_error(f"Error updating donor agency contact: {str(e)}")
    
    def create_follow_up_task(self):
        """Create a follow-up task if required"""
        if self.requires_follow_up and self.follow_up_date and not self.get("_follow_up_task_created"):
            try:
                task = frappe.new_doc("Task")
                task.subject = f"Follow-up: {self.subject}"
                task.description = f"Follow-up required for correspondence with {self.donor_agency}"
                task.due_date = self.follow_up_date
                task.assigned_to = self.assigned_to
                task.priority = self.priority
                task.reference_type = "One Donor Agency Correspondence"
                task.reference_name = self.name
                task.insert()
                
                # Mark as created to avoid duplicates
                self._follow_up_task_created = True
                
                frappe.msgprint(f"Follow-up task created: {task.name}")
            except Exception as e:
                frappe.log_error(f"Error creating follow-up task: {str(e)}")
    
    @frappe.whitelist()
    def send_email(self):
        """Send email correspondence"""
        if not self.email:
            frappe.throw("Email address is required to send correspondence")
        
        try:
            # Create email
            email_doc = frappe.new_doc("Email")
            email_doc.recipients = self.email
            email_doc.subject = self.subject
            email_doc.content = self.content
            email_doc.sender = frappe.session.user
            email_doc.send_after = get_datetime()
            email_doc.insert()
            
            # Update status
            self.status = "Sent"
            self.save()
            
            frappe.msgprint("Email sent successfully")
            return email_doc.name
            
        except Exception as e:
            frappe.throw(f"Error sending email: {str(e)}")
    
    @frappe.whitelist()
    def mark_as_replied(self):
        """Mark correspondence as replied"""
        self.status = "Replied"
        self.save()
        frappe.msgprint("Correspondence marked as replied")
    
    @frappe.whitelist()
    def schedule_follow_up(self, days=7):
        """Schedule follow-up"""
        self.requires_follow_up = 1
        self.follow_up_date = add_days(today(), days)
        self.save()
        frappe.msgprint(f"Follow-up scheduled for {self.follow_up_date}")
    
    @frappe.whitelist()
    def close_correspondence(self):
        """Close correspondence"""
        self.status = "Closed"
        self.requires_follow_up = 0
        self.save()
        frappe.msgprint("Correspondence closed")


@frappe.whitelist()
def get_correspondence_summary(donor_agency):
    """Get correspondence summary for a donor agency"""
    correspondences = frappe.get_all(
        "One Donor Agency Correspondence",
        filters={"donor_agency": donor_agency},
        fields=["name", "subject", "correspondence_type", "status", "created", "outcome"]
    )
    
    summary = {
        "total": len(correspondences),
        "by_type": {},
        "by_status": {},
        "recent": correspondences[:5]
    }
    
    for corr in correspondences:
        # Count by type
        corr_type = corr.correspondence_type
        summary["by_type"][corr_type] = summary["by_type"].get(corr_type, 0) + 1
        
        # Count by status
        status = corr.status
        summary["by_status"][status] = summary["by_status"].get(status, 0) + 1
    
    return summary


@frappe.whitelist()
def get_due_follow_ups():
    """Get correspondences due for follow-up"""
    due_correspondences = frappe.get_all(
        "One Donor Agency Correspondence",
        filters={
            "requires_follow_up": 1,
            "follow_up_date": ["<=", today()],
            "status": ["!=", "Closed"]
        },
        fields=["name", "donor_agency", "subject", "follow_up_date", "assigned_to"]
    )
    
    return due_correspondences


@frappe.whitelist()
def create_initial_contact(donor_agency, subject, content, contact_person=None, email=None):
    """Create initial contact correspondence"""
    try:
        # Get donor agency details
        agency = frappe.get_doc("One Donor Agency", donor_agency)
        
        # Create correspondence
        correspondence = frappe.new_doc("One Donor Agency Correspondence")
        correspondence.donor_agency = donor_agency
        correspondence.correspondence_type = "Initial Contact"
        correspondence.subject = subject
        correspondence.content = content
        correspondence.communication_method = "Email"
        correspondence.direction = "Outgoing"
        correspondence.contact_person = contact_person or agency.contact_person
        correspondence.email = email or agency.email
        correspondence.phone = agency.phone
        correspondence.requires_follow_up = 1
        correspondence.follow_up_date = add_days(today(), 7)
        correspondence.status = "Draft"
        correspondence.priority = "Medium"
        correspondence.insert()
        
        return correspondence.name
        
    except Exception as e:
        frappe.throw(f"Error creating initial contact: {str(e)}")


@frappe.whitelist()
def get_email_templates():
    """Get available email templates"""
    templates = [
        {
            "name": "Initial Contact",
            "subject": "Introduction - One School Initiative Partnership Opportunity",
            "content": """Dear {contact_person},

I hope this email finds you well. I am writing to introduce the One School Initiative, a non-profit organization dedicated to improving education in Nigeria through school infrastructure development, teacher training, and student support programs.

We are reaching out to explore potential partnership opportunities with {agency_name}. Your organization's commitment to {funding_focus} aligns perfectly with our mission to transform education in underserved communities.

We would be grateful for the opportunity to discuss how we might work together to create lasting impact in Nigerian schools.

Thank you for your time and consideration.

Best regards,
{your_name}
{your_title}
One School Initiative
{your_contact}"""
        },
        {
            "name": "Follow-up",
            "subject": "Follow-up: Partnership Discussion - One School Initiative",
            "content": """Dear {contact_person},

I hope you are doing well. I wanted to follow up on our previous correspondence regarding potential partnership opportunities between One School Initiative and {agency_name}.

We remain very interested in exploring how we might collaborate to improve education outcomes in Nigeria. We would appreciate the opportunity to discuss this further at your convenience.

Please let us know if you would like to schedule a call or meeting to explore potential collaboration.

Thank you for your time.

Best regards,
{your_name}
{your_title}
One School Initiative
{your_contact}"""
        },
        {
            "name": "Thank You",
            "subject": "Thank You - One School Initiative",
            "content": """Dear {contact_person},

Thank you for taking the time to speak with us about potential partnership opportunities. We greatly appreciate your interest in the One School Initiative and our mission to improve education in Nigeria.

We look forward to continuing our discussions and exploring how we might work together to create positive impact in Nigerian schools.

Thank you again for your time and consideration.

Best regards,
{your_name}
{your_title}
One School Initiative
{your_contact}"""
        }
    ]
    
    return templates
