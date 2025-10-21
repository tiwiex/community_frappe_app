# Copyright (c) 2024, One School Initiative and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import today, add_days


def get_dashboard_data():
    """Get dashboard data for One Donor Agency"""
    return {
        "fieldname": "name",
        "transactions": [
            {
                "label": _("Communications"),
                "items": ["One Donor Agency Correspondence"]
            },
            {
                "label": _("Proposals"),
                "items": ["One Donor Agency Proposal"]
            },
            {
                "label": _("Tasks"),
                "items": ["Task"]
            },
            {
                "label": _("Calendar Events"),
                "items": ["Event"]
            }
        ],
        "charts": [
            {
                "title": _("Communication Status"),
                "chart": get_communication_status_chart()
            },
            {
                "title": _("Proposal Status"),
                "chart": get_proposal_status_chart()
            },
            {
                "title": _("Communication Trends"),
                "chart": get_communication_trends_chart()
            },
            {
                "title": _("Proposal Success Rate"),
                "chart": get_proposal_success_chart()
            }
        ]
    }


def get_communication_status_chart():
    """Get communication status chart data"""
    try:
        # Get communication status counts
        status_counts = frappe.db.sql("""
            SELECT status, COUNT(*) as count
            FROM `tabOne Donor Agency Correspondence`
            WHERE donor_agency = %s
            GROUP BY status
        """, (frappe.form_dict.name,), as_dict=True)
        
        chart_data = {
            "labels": [],
            "datasets": [{
                "name": "Communications",
                "values": []
            }]
        }
        
        for status in status_counts:
            chart_data["labels"].append(status.status)
            chart_data["datasets"][0]["values"].append(status.count)
        
        return {
            "type": "pie",
            "data": chart_data
        }
        
    except Exception as e:
        frappe.log_error(f"Error getting communication status chart: {str(e)}")
        return None


def get_proposal_status_chart():
    """Get proposal status chart data"""
    try:
        # Get proposal status counts
        status_counts = frappe.db.sql("""
            SELECT status, COUNT(*) as count
            FROM `tabOne Donor Agency Proposal`
            WHERE donor_agency = %s
            GROUP BY status
        """, (frappe.form_dict.name,), as_dict=True)
        
        chart_data = {
            "labels": [],
            "datasets": [{
                "name": "Proposals",
                "values": []
            }]
        }
        
        for status in status_counts:
            chart_data["labels"].append(status.status)
            chart_data["datasets"][0]["values"].append(status.count)
        
        return {
            "type": "pie",
            "data": chart_data
        }
        
    except Exception as e:
        frappe.log_error(f"Error getting proposal status chart: {str(e)}")
        return None


def get_communication_trends_chart():
    """Get communication trends chart data"""
    try:
        # Get communication trends over last 6 months
        trends_data = frappe.db.sql("""
            SELECT 
                DATE_FORMAT(created, '%Y-%m') as month,
                COUNT(*) as count,
                correspondence_type
            FROM `tabOne Donor Agency Correspondence`
            WHERE donor_agency = %s
            AND created >= DATE_SUB(NOW(), INTERVAL 6 MONTH)
            GROUP BY DATE_FORMAT(created, '%Y-%m'), correspondence_type
            ORDER BY month
        """, (frappe.form_dict.name,), as_dict=True)
        
        chart_data = {
            "labels": [],
            "datasets": []
        }
        
        # Group by correspondence type
        type_data = {}
        for trend in trends_data:
            if trend.correspondence_type not in type_data:
                type_data[trend.correspondence_type] = {}
            type_data[trend.correspondence_type][trend.month] = trend.count
        
        # Create datasets for each type
        for corr_type, months in type_data.items():
            chart_data["datasets"].append({
                "name": corr_type,
                "values": [months.get(month, 0) for month in chart_data["labels"]]
            })
        
        return {
            "type": "line",
            "data": chart_data
        }
        
    except Exception as e:
        frappe.log_error(f"Error getting communication trends chart: {str(e)}")
        return None


def get_proposal_success_chart():
    """Get proposal success rate chart data"""
    try:
        # Get proposal success rate over time
        success_data = frappe.db.sql("""
            SELECT 
                DATE_FORMAT(created, '%Y-%m') as month,
                COUNT(*) as total,
                COUNT(CASE WHEN outcome = 'Approved' THEN 1 END) as approved
            FROM `tabOne Donor Agency Proposal`
            WHERE donor_agency = %s
            AND created >= DATE_SUB(NOW(), INTERVAL 6 MONTH)
            GROUP BY DATE_FORMAT(created, '%Y-%m')
            ORDER BY month
        """, (frappe.form_dict.name,), as_dict=True)
        
        chart_data = {
            "labels": [data.month for data in success_data],
            "datasets": [
                {
                    "name": "Total Proposals",
                    "values": [data.total for data in success_data]
                },
                {
                    "name": "Approved Proposals",
                    "values": [data.approved for data in success_data]
                }
            ]
        }
        
        return {
            "type": "bar",
            "data": chart_data
        }
        
    except Exception as e:
        frappe.log_error(f"Error getting proposal success chart: {str(e)}")
        return None


@frappe.whitelist()
def get_agency_quick_actions(agency_name):
    """Get quick actions for an agency"""
    try:
        agency = frappe.get_doc("One Donor Agency", agency_name)
        
        actions = [
            {
                "label": "New Communication",
                "action": "new_communication",
                "icon": "envelope",
                "color": "primary",
                "description": "Create a new communication with this agency"
            },
            {
                "label": "New Proposal",
                "action": "new_proposal",
                "icon": "file-alt",
                "color": "success",
                "description": "Create a new proposal for this agency"
            },
            {
                "label": "Initial Contact Workflow",
                "action": "initial_contact_workflow",
                "icon": "handshake",
                "color": "info",
                "description": "Start initial contact workflow"
            },
            {
                "label": "Follow-up Workflow",
                "action": "follow_up_workflow",
                "icon": "redo",
                "color": "warning",
                "description": "Create follow-up workflow"
            }
        ]
        
        return actions
        
    except Exception as e:
        frappe.log_error(f"Error getting quick actions: {str(e)}")
        return []


@frappe.whitelist()
def get_agency_recent_activity(agency_name, limit=10):
    """Get recent activity for an agency"""
    try:
        activities = []
        
        # Get recent correspondences
        correspondences = frappe.get_all(
            "One Donor Agency Correspondence",
            filters={"donor_agency": agency_name},
            fields=["name", "subject", "correspondence_type", "status", "created", "priority"],
            order_by="created desc",
            limit=5
        )
        
        for corr in correspondences:
            activities.append({
                "type": "Correspondence",
                "title": corr.subject,
                "subtitle": f"{corr.correspondence_type} • {corr.status}",
                "date": corr.created,
                "priority": corr.priority,
                "link": f"/app/one-donor-agency-correspondence/{corr.name}"
            })
        
        # Get recent proposals
        proposals = frappe.get_all(
            "One Donor Agency Proposal",
            filters={"donor_agency": agency_name},
            fields=["name", "proposal_title", "status", "created", "priority"],
            order_by="created desc",
            limit=5
        )
        
        for proposal in proposals:
            activities.append({
                "type": "Proposal",
                "title": proposal.proposal_title,
                "subtitle": f"Proposal • {proposal.status}",
                "date": proposal.created,
                "priority": proposal.priority,
                "link": f"/app/one-donor-agency-proposal/{proposal.name}"
            })
        
        # Sort by date and limit
        activities.sort(key=lambda x: x["date"], reverse=True)
        return activities[:limit]
        
    except Exception as e:
        frappe.log_error(f"Error getting recent activity: {str(e)}")
        return []


@frappe.whitelist()
def get_agency_statistics(agency_name):
    """Get statistics for an agency"""
    try:
        stats = {}
        
        # Communication statistics
        comm_stats = frappe.db.sql("""
            SELECT 
                COUNT(*) as total,
                COUNT(CASE WHEN status = 'Replied' THEN 1 END) as replied,
                COUNT(CASE WHEN status = 'Sent' THEN 1 END) as sent,
                COUNT(CASE WHEN status = 'Draft' THEN 1 END) as draft
            FROM `tabOne Donor Agency Correspondence`
            WHERE donor_agency = %s
        """, (agency_name,), as_dict=True)[0]
        
        stats["communications"] = {
            "total": comm_stats.total,
            "replied": comm_stats.replied,
            "sent": comm_stats.sent,
            "draft": comm_stats.draft,
            "response_rate": round((comm_stats.replied / comm_stats.total * 100) if comm_stats.total > 0 else 0, 1)
        }
        
        # Proposal statistics
        prop_stats = frappe.db.sql("""
            SELECT 
                COUNT(*) as total,
                COUNT(CASE WHEN status = 'Approved' THEN 1 END) as approved,
                COUNT(CASE WHEN status = 'Rejected' THEN 1 END) as rejected,
                COUNT(CASE WHEN status = 'Under Review' THEN 1 END) as under_review,
                SUM(CASE WHEN status = 'Approved' THEN requested_amount ELSE 0 END) as total_approved_amount
            FROM `tabOne Donor Agency Proposal`
            WHERE donor_agency = %s
        """, (agency_name,), as_dict=True)[0]
        
        stats["proposals"] = {
            "total": prop_stats.total,
            "approved": prop_stats.approved,
            "rejected": prop_stats.rejected,
            "under_review": prop_stats.under_review,
            "success_rate": round((prop_stats.approved / prop_stats.total * 100) if prop_stats.total > 0 else 0, 1),
            "total_approved_amount": prop_stats.total_approved_amount or 0
        }
        
        # Upcoming deadlines
        upcoming_deadlines = frappe.db.sql("""
            SELECT name, proposal_title, deadline, priority
            FROM `tabOne Donor Agency Proposal`
            WHERE donor_agency = %s 
            AND deadline >= %s 
            AND status IN ('Draft', 'Submitted', 'Under Review')
            ORDER BY deadline ASC
            LIMIT 5
        """, (agency_name, today()), as_dict=True)
        
        stats["upcoming_deadlines"] = upcoming_deadlines
        
        # Overdue follow-ups
        overdue_followups = frappe.db.sql("""
            SELECT name, subject, follow_up_date, priority
            FROM `tabOne Donor Agency Correspondence`
            WHERE donor_agency = %s 
            AND follow_up_date < %s 
            AND status != 'Closed'
            ORDER BY follow_up_date ASC
            LIMIT 5
        """, (agency_name, today()), as_dict=True)
        
        stats["overdue_followups"] = overdue_followups
        
        return stats
        
    except Exception as e:
        frappe.log_error(f"Error getting agency statistics: {str(e)}")
        return {}


@frappe.whitelist()
def create_agency_quick_communication(agency_name, subject, content, correspondence_type="Follow-up"):
    """Create a quick communication for an agency from the dashboard"""
    try:
        from one_app.one_school_app.doctype.one_donor_agency.one_donor_agency import create_quick_communication
        return create_quick_communication(agency_name, subject, content, correspondence_type)
    except Exception as e:
        frappe.throw(f"Error creating quick communication: {str(e)}")


@frappe.whitelist()
def create_agency_quick_proposal(agency_name, proposal_title, requested_amount, currency="NGN (Naira)"):
    """Create a quick proposal for an agency from the dashboard"""
    try:
        from one_app.one_school_app.doctype.one_donor_agency.one_donor_agency import create_quick_proposal
        return create_quick_proposal(agency_name, proposal_title, requested_amount, currency)
    except Exception as e:
        frappe.throw(f"Error creating quick proposal: {str(e)}")
