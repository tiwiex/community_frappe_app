# Copyright (c) 2024, One School Initiative and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import today, add_days, get_datetime
from frappe.desk.form.assign_to import add as assign_task


class OneDonorAgencyWorkflow(Document):
    pass


@frappe.whitelist()
def create_initial_contact_workflow(donor_agency):
    """Create initial contact workflow for a donor agency"""
    try:
        # Get donor agency details
        agency = frappe.get_doc("One Donor Agency", donor_agency)
        
        # Create initial contact correspondence
        correspondence = frappe.new_doc("One Donor Agency Correspondence")
        correspondence.donor_agency = donor_agency
        correspondence.correspondence_type = "Initial Contact"
        correspondence.subject = f"Introduction - One School Initiative Partnership Opportunity"
        correspondence.content = f"""Dear {agency.contact_person or 'Team'},

I hope this email finds you well. I am writing to introduce the One School Initiative, a non-profit organization dedicated to improving education in Nigeria through school infrastructure development, teacher training, and student support programs.

We are reaching out to explore potential partnership opportunities with {agency.agency_name}. Your organization's commitment to {', '.join(agency.funding_focus or [])} aligns perfectly with our mission to transform education in underserved communities.

We would be grateful for the opportunity to discuss how we might work together to create lasting impact in Nigerian schools.

Thank you for your time and consideration.

Best regards,
One School Initiative Team"""
        correspondence.communication_method = "Email"
        correspondence.direction = "Outgoing"
        correspondence.contact_person = agency.contact_person
        correspondence.email = agency.email
        correspondence.phone = agency.phone
        correspondence.requires_follow_up = 1
        correspondence.follow_up_date = add_days(today(), 7)
        correspondence.status = "Draft"
        correspondence.priority = "High" if agency.priority == "High" else "Medium"
        correspondence.insert()
        
        # Create follow-up task
        create_follow_up_task(correspondence.name, "Initial Contact Follow-up", 7)
        
        return correspondence.name
        
    except Exception as e:
        frappe.throw(f"Error creating initial contact workflow: {str(e)}")


@frappe.whitelist()
def create_follow_up_workflow(donor_agency, correspondence_id=None):
    """Create follow-up workflow for a donor agency"""
    try:
        agency = frappe.get_doc("One Donor Agency", donor_agency)
        
        # Create follow-up correspondence
        correspondence = frappe.new_doc("One Donor Agency Correspondence")
        correspondence.donor_agency = donor_agency
        correspondence.correspondence_type = "Follow-up"
        correspondence.subject = f"Follow-up: Partnership Discussion - One School Initiative"
        correspondence.content = f"""Dear {agency.contact_person or 'Team'},

I hope you are doing well. I wanted to follow up on our previous correspondence regarding potential partnership opportunities between One School Initiative and {agency.agency_name}.

We remain very interested in exploring how we might collaborate to improve education outcomes in Nigeria. We would appreciate the opportunity to discuss this further at your convenience.

Please let us know if you would like to schedule a call or meeting to explore potential collaboration.

Thank you for your time.

Best regards,
One School Initiative Team"""
        correspondence.communication_method = "Email"
        correspondence.direction = "Outgoing"
        correspondence.contact_person = agency.contact_person
        correspondence.email = agency.email
        correspondence.phone = agency.phone
        correspondence.requires_follow_up = 1
        correspondence.follow_up_date = add_days(today(), 14)
        correspondence.status = "Draft"
        correspondence.priority = "Medium"
        correspondence.insert()
        
        # Create follow-up task
        create_follow_up_task(correspondence.name, "Follow-up Response", 14)
        
        return correspondence.name
        
    except Exception as e:
        frappe.throw(f"Error creating follow-up workflow: {str(e)}")


@frappe.whitelist()
def create_proposal_workflow(donor_agency, proposal_title, requested_amount):
    """Create proposal workflow for a donor agency"""
    try:
        agency = frappe.get_doc("One Donor Agency", donor_agency)
        
        # Create proposal
        proposal = frappe.new_doc("One Donor Agency Proposal")
        proposal.donor_agency = donor_agency
        proposal.proposal_title = proposal_title
        proposal.proposal_type = "Project Proposal"
        proposal.project_name = proposal_title
        proposal.project_description = f"Education improvement project for {agency.agency_name} partnership"
        proposal.requested_amount = requested_amount
        proposal.currency = agency.currency or "NGN (Naira)"
        proposal.submission_date = today()
        proposal.deadline = add_days(today(), 30)
        proposal.status = "Draft"
        proposal.priority = "High" if agency.priority == "High" else "Medium"
        proposal.insert()
        
        # Create proposal correspondence
        correspondence = frappe.new_doc("One Donor Agency Correspondence")
        correspondence.donor_agency = donor_agency
        correspondence.correspondence_type = "Proposal Submission"
        correspondence.subject = f"Proposal Submission: {proposal_title}"
        correspondence.content = f"""Dear {agency.contact_person or 'Team'},

We are pleased to submit our proposal for {proposal_title} to {agency.agency_name}.

This proposal outlines our plan to improve education outcomes in Nigeria through our partnership with your organization. We believe this collaboration will create significant impact in the communities we serve.

We look forward to your review and feedback.

Best regards,
One School Initiative Team"""
        correspondence.communication_method = "Email"
        correspondence.direction = "Outgoing"
        correspondence.contact_person = agency.contact_person
        correspondence.email = agency.email
        correspondence.phone = agency.phone
        correspondence.related_proposal = proposal.name
        correspondence.requires_follow_up = 1
        correspondence.follow_up_date = add_days(today(), 14)
        correspondence.status = "Draft"
        correspondence.priority = "High"
        correspondence.insert()
        
        # Create follow-up task
        create_follow_up_task(correspondence.name, "Proposal Follow-up", 14)
        
        return {
            "proposal": proposal.name,
            "correspondence": correspondence.name
        }
        
    except Exception as e:
        frappe.throw(f"Error creating proposal workflow: {str(e)}")


def create_follow_up_task(correspondence_name, task_subject, days):
    """Create follow-up task for correspondence"""
    try:
        correspondence = frappe.get_doc("One Donor Agency Correspondence", correspondence_name)
        
        task = frappe.new_doc("Task")
        task.subject = f"{task_subject} - {correspondence.donor_agency}"
        task.description = f"Follow up on correspondence: {correspondence.subject}"
        task.due_date = add_days(today(), days)
        task.priority = correspondence.priority
        task.reference_type = "One Donor Agency Correspondence"
        task.reference_name = correspondence_name
        task.insert()
        
        return task.name
        
    except Exception as e:
        frappe.log_error(f"Error creating follow-up task: {str(e)}")


@frappe.whitelist()
def get_workflow_dashboard():
    """Get workflow dashboard data"""
    dashboard = {
        "total_agencies": 0,
        "active_correspondences": 0,
        "pending_follow_ups": 0,
        "active_proposals": 0,
        "upcoming_deadlines": [],
        "recent_activities": []
    }
    
    # Get donor agencies count
    dashboard["total_agencies"] = frappe.db.count("One Donor Agency", {"status": "Active"})
    
    # Get active correspondences
    dashboard["active_correspondences"] = frappe.db.count(
        "One Donor Agency Correspondence",
        {"status": ["in", ["Draft", "Sent", "Delivered", "Read"]]}
    )
    
    # Get pending follow-ups
    dashboard["pending_follow_ups"] = frappe.db.count(
        "One Donor Agency Correspondence",
        {
            "requires_follow_up": 1,
            "follow_up_date": ["<=", today()],
            "status": ["!=", "Closed"]
        }
    )
    
    # Get active proposals
    dashboard["active_proposals"] = frappe.db.count(
        "One Donor Agency Proposal",
        {"status": ["in", ["Draft", "Submitted", "Under Review"]]}
    )
    
    # Get upcoming deadlines
    upcoming_deadlines = frappe.get_all(
        "One Donor Agency Proposal",
        filters={
            "deadline": [">=", today()],
            "status": ["in", ["Draft", "Submitted", "Under Review"]]
        },
        fields=["name", "proposal_title", "donor_agency", "deadline"],
        order_by="deadline",
        limit=5
    )
    
    for proposal in upcoming_deadlines:
        days_to_deadline = (proposal.deadline - today()).days
        dashboard["upcoming_deadlines"].append({
            "name": proposal.name,
            "title": proposal.proposal_title,
            "donor_agency": proposal.donor_agency,
            "deadline": proposal.deadline,
            "days_remaining": days_to_deadline
        })
    
    # Get recent activities
    recent_correspondences = frappe.get_all(
        "One Donor Agency Correspondence",
        fields=["name", "donor_agency", "subject", "correspondence_type", "created"],
        order_by="created desc",
        limit=5
    )
    
    for corr in recent_correspondences:
        dashboard["recent_activities"].append({
            "type": "Correspondence",
            "title": corr.subject,
            "donor_agency": corr.donor_agency,
            "date": corr.created,
            "correspondence_type": corr.correspondence_type
        })
    
    return dashboard


@frappe.whitelist()
def automate_follow_up_reminders():
    """Automate follow-up reminders for overdue correspondences"""
    try:
        # Get overdue follow-ups
        overdue_correspondences = frappe.get_all(
            "One Donor Agency Correspondence",
            filters={
                "requires_follow_up": 1,
                "follow_up_date": ["<", today()],
                "status": ["!=", "Closed"]
            },
            fields=["name", "donor_agency", "subject", "assigned_to"]
        )
        
        for corr in overdue_correspondences:
            # Create urgent task for overdue follow-up
            task = frappe.new_doc("Task")
            task.subject = f"URGENT: Overdue Follow-up - {corr.donor_agency}"
            task.description = f"Follow-up is overdue for: {corr.subject}"
            task.due_date = today()
            task.priority = "Urgent"
            task.assigned_to = corr.assigned_to
            task.reference_type = "One Donor Agency Correspondence"
            task.reference_name = corr.name
            task.insert()
        
        return f"Created {len(overdue_correspondences)} urgent follow-up tasks"
        
    except Exception as e:
        frappe.log_error(f"Error in automate_follow_up_reminders: {str(e)}")
        return f"Error: {str(e)}"


@frappe.whitelist()
def get_agency_communication_summary(donor_agency):
    """Get communication summary for a specific donor agency"""
    try:
        # Get all correspondences for the agency
        correspondences = frappe.get_all(
            "One Donor Agency Correspondence",
            filters={"donor_agency": donor_agency},
            fields=["name", "subject", "correspondence_type", "status", "created", "outcome"]
        )
        
        # Get all proposals for the agency
        proposals = frappe.get_all(
            "One Donor Agency Proposal",
            filters={"donor_agency": donor_agency},
            fields=["name", "proposal_title", "status", "requested_amount", "currency", "outcome"]
        )
        
        summary = {
            "total_correspondences": len(correspondences),
            "total_proposals": len(proposals),
            "correspondence_by_type": {},
            "correspondence_by_status": {},
            "proposal_by_status": {},
            "recent_activities": []
        }
        
        # Analyze correspondences
        for corr in correspondences:
            corr_type = corr.correspondence_type
            status = corr.status
            
            summary["correspondence_by_type"][corr_type] = summary["correspondence_by_type"].get(corr_type, 0) + 1
            summary["correspondence_by_status"][status] = summary["correspondence_by_status"].get(status, 0) + 1
        
        # Analyze proposals
        for proposal in proposals:
            status = proposal.status
            summary["proposal_by_status"][status] = summary["proposal_by_status"].get(status, 0) + 1
        
        # Get recent activities (last 5)
        recent_correspondences = sorted(correspondences, key=lambda x: x.created, reverse=True)[:3]
        recent_proposals = sorted(proposals, key=lambda x: x.name, reverse=True)[:2]
        
        for corr in recent_correspondences:
            summary["recent_activities"].append({
                "type": "Correspondence",
                "title": corr.subject,
                "date": corr.created,
                "status": corr.status
            })
        
        for proposal in recent_proposals:
            summary["recent_activities"].append({
                "type": "Proposal",
                "title": proposal.proposal_title,
                "date": proposal.name,
                "status": proposal.status
            })
        
        return summary
        
    except Exception as e:
        frappe.throw(f"Error getting communication summary: {str(e)}")
