# Copyright (c) 2024, One School Initiative and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import today, add_days, get_datetime
import json


class OneDonorAgencyProposal(Document):
    def validate(self):
        """Validate the proposal record"""
        self.validate_dates()
        self.validate_budget()
        self.set_title()
        
    def validate_dates(self):
        """Validate proposal dates"""
        if self.deadline and self.deadline < today():
            frappe.throw("Application deadline cannot be in the past")
        
        if self.submission_date and self.deadline and self.submission_date > self.deadline:
            frappe.throw("Submission date cannot be after the deadline")
        
        if self.project_start_date and self.project_end_date:
            if self.project_start_date >= self.project_end_date:
                frappe.throw("Project start date must be before end date")
    
    def validate_budget(self):
        """Validate budget information"""
        if self.requested_amount and self.requested_amount <= 0:
            frappe.throw("Requested amount must be greater than zero")
    
    def set_title(self):
        """Set the title for the document"""
        if self.proposal_title:
            self.title = self.proposal_title
    
    def before_save(self):
        """Actions to perform before saving"""
        self.calculate_project_duration()
        self.update_success_probability()
    
    def calculate_project_duration(self):
        """Calculate project duration from start and end dates"""
        if self.project_start_date and self.project_end_date:
            from frappe.utils import date_diff
            duration = date_diff(self.project_end_date, self.project_start_date)
            if duration > 0:
                self.project_duration = duration // 30  # Convert to months
    
    def update_success_probability(self):
        """Update success probability based on various factors"""
        probability = "Medium"  # Default
        
        # Factor in donor agency relationship
        if self.donor_agency:
            agency = frappe.get_doc("One Donor Agency", self.donor_agency)
            if agency.priority == "High":
                probability = "High"
            elif agency.priority == "Low":
                probability = "Low"
        
        # Factor in deadline proximity
        if self.deadline:
            days_to_deadline = (self.deadline - today()).days
            if days_to_deadline < 7:
                probability = "Low"
            elif days_to_deadline > 30:
                probability = "High"
        
        self.success_probability = probability
    
    @frappe.whitelist()
    def submit_proposal(self):
        """Submit the proposal"""
        if self.status != "Draft":
            frappe.throw("Only draft proposals can be submitted")
        
        self.status = "Submitted"
        self.submission_date = today()
        self.save()
        
        # Create correspondence record
        self.create_submission_correspondence()
        
        frappe.msgprint("Proposal submitted successfully")
    
    def create_submission_correspondence(self):
        """Create correspondence record for proposal submission"""
        try:
            correspondence = frappe.new_doc("One Donor Agency Correspondence")
            correspondence.donor_agency = self.donor_agency
            correspondence.correspondence_type = "Proposal Submission"
            correspondence.subject = f"Proposal Submission: {self.proposal_title}"
            correspondence.content = f"Proposal '{self.proposal_title}' has been submitted to {self.donor_agency}."
            correspondence.communication_method = "Email"
            correspondence.direction = "Outgoing"
            correspondence.status = "Sent"
            correspondence.related_proposal = self.name
            correspondence.insert()
        except Exception as e:
            frappe.log_error(f"Error creating submission correspondence: {str(e)}")
    
    @frappe.whitelist()
    def update_outcome(self, outcome, notes=None):
        """Update proposal outcome"""
        self.outcome = outcome
        if notes:
            self.outcome_notes = notes
        
        if outcome == "Approved":
            self.status = "Approved"
        elif outcome == "Rejected":
            self.status = "Rejected"
        
        self.save()
        frappe.msgprint(f"Proposal outcome updated to: {outcome}")
    
    @frappe.whitelist()
    def create_follow_up_task(self, days=7):
        """Create follow-up task for the proposal"""
        try:
            task = frappe.new_doc("Task")
            task.subject = f"Follow-up: {self.proposal_title}"
            task.description = f"Follow up on proposal status with {self.donor_agency}"
            task.due_date = add_days(today(), days)
            task.assigned_to = self.project_manager
            task.priority = self.priority
            task.reference_type = "One Donor Agency Proposal"
            task.reference_name = self.name
            task.insert()
            
            frappe.msgprint(f"Follow-up task created: {task.name}")
        except Exception as e:
            frappe.throw(f"Error creating follow-up task: {str(e)}")


@frappe.whitelist()
def get_proposal_dashboard():
    """Get proposal dashboard data"""
    dashboard = {
        "total_proposals": 0,
        "by_status": {},
        "by_priority": {},
        "upcoming_deadlines": [],
        "recent_activity": []
    }
    
    # Get all proposals
    proposals = frappe.get_all(
        "One Donor Agency Proposal",
        fields=["name", "proposal_title", "donor_agency", "status", "priority", "deadline", "requested_amount", "currency"]
    )
    
    dashboard["total_proposals"] = len(proposals)
    
    # Count by status and priority
    for proposal in proposals:
        status = proposal.status
        priority = proposal.priority
        
        dashboard["by_status"][status] = dashboard["by_status"].get(status, 0) + 1
        dashboard["by_priority"][priority] = dashboard["by_priority"].get(priority, 0) + 1
        
        # Upcoming deadlines (next 30 days)
        if proposal.deadline:
            days_to_deadline = (proposal.deadline - today()).days
            if 0 <= days_to_deadline <= 30:
                dashboard["upcoming_deadlines"].append({
                    "name": proposal.name,
                    "title": proposal.proposal_title,
                    "donor_agency": proposal.donor_agency,
                    "deadline": proposal.deadline,
                    "days_remaining": days_to_deadline
                })
    
    # Sort upcoming deadlines by days remaining
    dashboard["upcoming_deadlines"].sort(key=lambda x: x["days_remaining"])
    
    return dashboard


@frappe.whitelist()
def get_proposals_by_agency(donor_agency):
    """Get all proposals for a specific donor agency"""
    proposals = frappe.get_all(
        "One Donor Agency Proposal",
        filters={"donor_agency": donor_agency},
        fields=["name", "proposal_title", "status", "requested_amount", "currency", "deadline", "outcome"]
    )
    
    return proposals


@frappe.whitelist()
def create_proposal_from_template(template_name, donor_agency, project_name):
    """Create a new proposal from a template"""
    templates = {
        "education_infrastructure": {
            "proposal_type": "Project Proposal",
            "project_description": "Development of school infrastructure including classrooms, libraries, and laboratories",
            "project_duration": 12,
            "target_beneficiaries": 500
        },
        "teacher_training": {
            "proposal_type": "Capacity Building",
            "project_description": "Comprehensive teacher training program to improve teaching quality",
            "project_duration": 6,
            "target_beneficiaries": 100
        },
        "student_support": {
            "proposal_type": "Project Proposal",
            "project_description": "Student support program including scholarships and learning materials",
            "project_duration": 24,
            "target_beneficiaries": 200
        }
    }
    
    if template_name not in templates:
        frappe.throw(f"Template '{template_name}' not found")
    
    template = templates[template_name]
    
    try:
        proposal = frappe.new_doc("One Donor Agency Proposal")
        proposal.donor_agency = donor_agency
        proposal.proposal_title = f"{project_name} - {template['proposal_type']}"
        proposal.proposal_type = template["proposal_type"]
        proposal.project_name = project_name
        proposal.project_description = template["project_description"]
        proposal.project_duration = template["project_duration"]
        proposal.target_beneficiaries = template["target_beneficiaries"]
        proposal.status = "Draft"
        proposal.priority = "Medium"
        proposal.insert()
        
        return proposal.name
        
    except Exception as e:
        frappe.throw(f"Error creating proposal from template: {str(e)}")


@frappe.whitelist()
def get_proposal_templates():
    """Get available proposal templates"""
    templates = [
        {
            "name": "education_infrastructure",
            "title": "Education Infrastructure Development",
            "description": "Template for school infrastructure projects"
        },
        {
            "name": "teacher_training",
            "title": "Teacher Training Program",
            "description": "Template for teacher capacity building projects"
        },
        {
            "name": "student_support",
            "title": "Student Support Program",
            "description": "Template for student support and scholarship projects"
        }
    ]
    
    return templates
