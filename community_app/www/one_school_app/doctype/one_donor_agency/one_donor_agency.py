# Copyright (c) 2024, One School Initiative and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import today, add_days, get_datetime


class OneDonorAgency(Document):
    def validate(self):
        self.validate_email()
        self.validate_phone()
        self.format_phone_number()
    
    def validate_email(self):
        """Validate email format"""
        if self.email and "@" not in self.email:
            frappe.throw("Please enter a valid email address")
    
    def validate_phone(self):
        """Validate phone number format"""
        if self.phone:
            # Remove all non-digit characters
            phone_digits = ''.join(filter(str.isdigit, self.phone))
            if len(phone_digits) < 10:
                frappe.throw("Please enter a valid phone number")
    
    def format_phone_number(self):
        """Format phone number consistently"""
        if self.phone:
            # Remove all non-digit characters
            phone_digits = ''.join(filter(str.isdigit, self.phone))
            if len(phone_digits) >= 10:
                # Format as +234-XXX-XXX-XXXX for Nigerian numbers
                if phone_digits.startswith('234'):
                    self.phone = f"+{phone_digits[:3]}-{phone_digits[3:6]}-{phone_digits[6:9]}-{phone_digits[9:]}"
                elif phone_digits.startswith('0'):
                    self.phone = f"+234-{phone_digits[1:4]}-{phone_digits[4:7]}-{phone_digits[7:]}"
                else:
                    self.phone = f"+234-{phone_digits[:3]}-{phone_digits[3:6]}-{phone_digits[6:]}"
    
    def mark_contact_made(self):
        """Update last contact date"""
        self.last_contact_date = today()
        self.save()
        frappe.msgprint("Contact date updated successfully")
    
    def schedule_follow_up(self, days=7):
        """Schedule next follow-up"""
        self.next_follow_up = add_days(today(), days)
        self.save()
        frappe.msgprint(f"Follow-up scheduled for {self.next_follow_up}")


@frappe.whitelist()
def get_donor_agencies_by_focus(focus_area):
    """Get donor agencies by funding focus area"""
    agencies = frappe.get_all(
        "One Donor Agency",
        filters={
            "funding_focus": ["like", f"%{focus_area}%"],
            "status": "Active"
        },
        fields=["name", "agency_name", "agency_type", "funding_range", "contact_person", "email"]
    )
    return agencies


@frappe.whitelist()
def get_high_priority_agencies():
    """Get high priority donor agencies"""
    agencies = frappe.get_all(
        "One Donor Agency",
        filters={
            "priority": "High",
            "status": "Active"
        },
        fields=["name", "agency_name", "agency_type", "contact_person", "email", "next_follow_up"]
    )
    return agencies


@frappe.whitelist()
def get_agencies_due_for_follow_up():
    """Get agencies that are due for follow-up"""
    agencies = frappe.get_all(
        "One Donor Agency",
        filters={
            "next_follow_up": ["<=", today()],
            "status": "Active"
        },
        fields=["name", "agency_name", "contact_person", "email", "next_follow_up"]
    )
    return agencies


@frappe.whitelist()
def get_agency_connection_dashboard(agency_name):
    """Get comprehensive connection dashboard for a specific donor agency"""
    try:
        # Get agency basic information
        agency = frappe.get_doc("One Donor Agency", agency_name)
        
        # Get all correspondences for this agency
        correspondences = frappe.get_all(
            "One Donor Agency Correspondence",
            filters={"donor_agency": agency_name},
            fields=[
                "name", "subject", "correspondence_type", "status", "priority", 
                "created", "outcome", "communication_method", "direction"
            ],
            order_by="created desc"
        )
        
        # Get all proposals for this agency
        proposals = frappe.get_all(
            "One Donor Agency Proposal",
            filters={"donor_agency": agency_name},
            fields=[
                "name", "proposal_title", "status", "requested_amount", "currency",
                "submission_date", "deadline", "outcome", "priority"
            ],
            order_by="created desc"
        )
        
        # Get recent activities (last 10)
        recent_activities = []
        
        # Add correspondences to activities
        for corr in correspondences[:5]:
            recent_activities.append({
                "type": "Correspondence",
                "title": corr.subject,
                "date": corr.created,
                "status": corr.status,
                "priority": corr.priority,
                "id": corr.name
            })
        
        # Add proposals to activities
        for proposal in proposals[:5]:
            recent_activities.append({
                "type": "Proposal",
                "title": proposal.proposal_title,
                "date": proposal.submission_date or proposal.name,
                "status": proposal.status,
                "priority": proposal.priority,
                "id": proposal.name
            })
        
        # Sort activities by date
        recent_activities.sort(key=lambda x: x["date"], reverse=True)
        recent_activities = recent_activities[:10]
        
        # Calculate statistics
        stats = {
            "total_correspondences": len(correspondences),
            "total_proposals": len(proposals),
            "correspondence_by_type": {},
            "correspondence_by_status": {},
            "proposal_by_status": {},
            "success_rate": 0,
            "response_rate": 0
        }
        
        # Analyze correspondences
        for corr in correspondences:
            corr_type = corr.correspondence_type
            status = corr.status
            
            stats["correspondence_by_type"][corr_type] = stats["correspondence_by_type"].get(corr_type, 0) + 1
            stats["correspondence_by_status"][status] = stats["correspondence_by_status"].get(status, 0) + 1
        
        # Analyze proposals
        for proposal in proposals:
            status = proposal.status
            stats["proposal_by_status"][status] = stats["proposal_by_status"].get(status, 0) + 1
        
        # Calculate success rate
        if proposals:
            successful_proposals = len([p for p in proposals if p.outcome == "Approved"])
            stats["success_rate"] = round((successful_proposals / len(proposals)) * 100, 1)
        
        # Calculate response rate
        if correspondences:
            replied_correspondences = len([c for c in correspondences if c.status in ["Replied", "Read"]])
            stats["response_rate"] = round((replied_correspondences / len(correspondences)) * 100, 1)
        
        # Get upcoming deadlines
        upcoming_deadlines = []
        for proposal in proposals:
            if proposal.deadline and proposal.status in ["Draft", "Submitted", "Under Review"]:
                days_to_deadline = (proposal.deadline - today()).days
                if days_to_deadline >= 0:
                    upcoming_deadlines.append({
                        "name": proposal.name,
                        "title": proposal.proposal_title,
                        "deadline": proposal.deadline,
                        "days_remaining": days_to_deadline,
                        "priority": proposal.priority
                    })
        
        upcoming_deadlines.sort(key=lambda x: x["days_remaining"])
        
        # Get overdue follow-ups
        overdue_followups = []
        for corr in correspondences:
            if corr.status in ["Sent", "Delivered", "Read"] and corr.created:
                days_since_created = (today() - corr.created).days
                if days_since_created > 7:  # More than a week without response
                    overdue_followups.append({
                        "name": corr.name,
                        "title": corr.subject,
                        "days_overdue": days_since_created - 7,
                        "priority": corr.priority
                    })
        
        # Get funding history
        funding_history = []
        for proposal in proposals:
            if proposal.requested_amount and proposal.currency:
                funding_history.append({
                    "date": proposal.submission_date or proposal.name,
                    "amount": proposal.requested_amount,
                    "currency": proposal.currency,
                    "status": proposal.status,
                    "outcome": proposal.outcome
                })
        
        # Sort funding history by date
        funding_history.sort(key=lambda x: x["date"], reverse=True)
        
        dashboard = {
            "agency_info": {
                "name": agency.agency_name,
                "type": agency.agency_type,
                "contact_person": agency.contact_person,
                "email": agency.email,
                "phone": agency.phone,
                "website": agency.website,
                "funding_focus": agency.funding_focus,
                "funding_range": agency.funding_range,
                "priority": agency.priority,
                "status": agency.status,
                "last_contact_date": agency.last_contact_date,
                "next_follow_up": agency.next_follow_up
            },
            "statistics": stats,
            "recent_activities": recent_activities,
            "upcoming_deadlines": upcoming_deadlines,
            "overdue_followups": overdue_followups,
            "funding_history": funding_history,
            "correspondences": correspondences[:10],  # Last 10 correspondences
            "proposals": proposals[:10]  # Last 10 proposals
        }
        
        return dashboard
        
    except Exception as e:
        frappe.throw(f"Error getting agency dashboard: {str(e)}")


@frappe.whitelist()
def create_quick_communication(agency_name, subject, content, correspondence_type="Follow-up"):
    """Create a quick communication for an agency"""
    try:
        agency = frappe.get_doc("One Donor Agency", agency_name)
        
        correspondence = frappe.new_doc("One Donor Agency Correspondence")
        correspondence.donor_agency = agency_name
        correspondence.correspondence_type = correspondence_type
        correspondence.subject = subject
        correspondence.content = content
        correspondence.communication_method = "Email"
        correspondence.direction = "Outgoing"
        correspondence.contact_person = agency.contact_person
        correspondence.email = agency.email
        correspondence.phone = agency.phone
        correspondence.requires_follow_up = 1
        correspondence.follow_up_date = add_days(today(), 7)
        correspondence.status = "Draft"
        correspondence.priority = "Medium"
        correspondence.insert()
        
        return correspondence.name
        
    except Exception as e:
        frappe.throw(f"Error creating quick communication: {str(e)}")


@frappe.whitelist()
def create_quick_proposal(agency_name, proposal_title, requested_amount, currency="NGN (Naira)"):
    """Create a quick proposal for an agency"""
    try:
        agency = frappe.get_doc("One Donor Agency", agency_name)
        
        proposal = frappe.new_doc("One Donor Agency Proposal")
        proposal.donor_agency = agency_name
        proposal.proposal_title = proposal_title
        proposal.proposal_type = "Project Proposal"
        proposal.project_name = proposal_title
        proposal.project_description = f"Project proposal for {agency.agency_name} partnership"
        proposal.requested_amount = requested_amount
        proposal.currency = currency
        proposal.submission_date = today()
        proposal.deadline = add_days(today(), 30)
        proposal.status = "Draft"
        proposal.priority = "Medium"
        proposal.insert()
        
        return proposal.name
        
    except Exception as e:
        frappe.throw(f"Error creating quick proposal: {str(e)}")


@frappe.whitelist()
def get_agency_communication_summary(agency_name):
    """Get communication summary for a specific donor agency"""
    try:
        # Get all correspondences for the agency
        correspondences = frappe.get_all(
            "One Donor Agency Correspondence",
            filters={"donor_agency": agency_name},
            fields=["name", "subject", "correspondence_type", "status", "created", "outcome"]
        )
        
        # Get all proposals for the agency
        proposals = frappe.get_all(
            "One Donor Agency Proposal",
            filters={"donor_agency": agency_name},
            fields=["name", "proposal_title", "status", "requested_amount", "currency", "outcome"]
        )
        
        summary = {
            "total_correspondences": len(correspondences),
            "total_proposals": len(proposals),
            "correspondence_by_type": {},
            "correspondence_by_status": {},
            "proposal_by_status": {},
            "recent": []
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
            summary["recent"].append({
                "type": "Correspondence",
                "title": corr.subject,
                "date": corr.created,
                "status": corr.status
            })
        
        for proposal in recent_proposals:
            summary["recent"].append({
                "type": "Proposal",
                "title": proposal.proposal_title,
                "date": proposal.name,
                "status": proposal.status
            })
        
        return summary
        
    except Exception as e:
        frappe.throw(f"Error getting communication summary: {str(e)}")