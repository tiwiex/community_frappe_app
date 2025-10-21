#!/usr/bin/env python3
"""
Communication Management System API
Provides REST API endpoints for the frontend communication management system
"""

import frappe
import json
from frappe import _
from frappe.utils import today, add_days, get_datetime, format_datetime
from frappe.model.document import Document
from frappe.utils.response import build_response


@frappe.whitelist(allow_guest=True)
def get_correspondence_list(filters=None, limit=20, offset=0):
    """Get list of correspondence records"""
    try:
        if filters:
            filters = json.loads(filters)
        else:
            filters = {}
        
        # Build the query
        conditions = []
        params = []
        
        if filters.get('search'):
            conditions.append("(subject LIKE %s OR content LIKE %s)")
            search_term = f"%{filters['search']}%"
            params.extend([search_term, search_term])
        
        if filters.get('status'):
            conditions.append("status = %s")
            params.append(filters['status'])
        
        if filters.get('priority'):
            conditions.append("priority = %s")
            params.append(filters['priority'])
        
        if filters.get('correspondence_type'):
            conditions.append("correspondence_type = %s")
            params.append(filters['correspondence_type'])
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        # Get correspondence records
        correspondence_list = frappe.db.sql(f"""
            SELECT 
                name,
                subject,
                content,
                status,
                priority,
                correspondence_type,
                donor_agency,
                created,
                modified,
                created_by,
                modified_by
            FROM `tabOne Donor Agency Correspondence`
            WHERE {where_clause}
            ORDER BY created DESC
            LIMIT %s OFFSET %s
        """, params + [limit, offset], as_dict=True)
        
        # Get total count
        total_count = frappe.db.sql(f"""
            SELECT COUNT(*) as count
            FROM `tabOne Donor Agency Correspondence`
            WHERE {where_clause}
        """, params, as_dict=True)[0].count
        
        return {
            "data": correspondence_list,
            "total": total_count,
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        frappe.log_error(f"Error getting correspondence list: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_correspondence_details(name):
    """Get details of a specific correspondence record"""
    try:
        correspondence = frappe.get_doc("One Donor Agency Correspondence", name)
        return {
            "name": correspondence.name,
            "subject": correspondence.subject,
            "content": correspondence.content,
            "status": correspondence.status,
            "priority": correspondence.priority,
            "correspondence_type": correspondence.correspondence_type,
            "donor_agency": correspondence.donor_agency,
            "created": correspondence.created,
            "modified": correspondence.modified,
            "created_by": correspondence.created_by,
            "modified_by": correspondence.modified_by
        }
    except Exception as e:
        frappe.log_error(f"Error getting correspondence details: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def create_correspondence(data):
    """Create a new correspondence record"""
    try:
        if isinstance(data, str):
            data = json.loads(data)
        
        # Create new correspondence
        correspondence = frappe.get_doc({
            "doctype": "One Donor Agency Correspondence",
            "subject": data.get("subject"),
            "content": data.get("content"),
            "status": data.get("status", "Draft"),
            "priority": data.get("priority", "Medium"),
            "correspondence_type": data.get("correspondence_type"),
            "donor_agency": data.get("donor_agency")
        })
        
        correspondence.insert()
        frappe.db.commit()
        
        return {
            "success": True,
            "message": "Correspondence created successfully",
            "name": correspondence.name
        }
        
    except Exception as e:
        frappe.log_error(f"Error creating correspondence: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def update_correspondence(name, data):
    """Update an existing correspondence record"""
    try:
        if isinstance(data, str):
            data = json.loads(data)
        
        correspondence = frappe.get_doc("One Donor Agency Correspondence", name)
        
        # Update fields
        for field, value in data.items():
            if hasattr(correspondence, field):
                setattr(correspondence, field, value)
        
        correspondence.save()
        frappe.db.commit()
        
        return {
            "success": True,
            "message": "Correspondence updated successfully"
        }
        
    except Exception as e:
        frappe.log_error(f"Error updating correspondence: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_proposals_list(filters=None, limit=20, offset=0):
    """Get list of proposal records"""
    try:
        if filters:
            filters = json.loads(filters)
        else:
            filters = {}
        
        # Build the query
        conditions = []
        params = []
        
        if filters.get('search'):
            conditions.append("(title LIKE %s OR description LIKE %s)")
            search_term = f"%{filters['search']}%"
            params.extend([search_term, search_term])
        
        if filters.get('status'):
            conditions.append("status = %s")
            params.append(filters['status'])
        
        if filters.get('donor_agency'):
            conditions.append("donor_agency = %s")
            params.append(filters['donor_agency'])
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        # Get proposal records
        proposals_list = frappe.db.sql(f"""
            SELECT 
                name,
                title,
                description,
                status,
                donor_agency,
                proposal_amount,
                currency,
                submission_date,
                created,
                modified
            FROM `tabOne Donor Agency Proposal`
            WHERE {where_clause}
            ORDER BY created DESC
            LIMIT %s OFFSET %s
        """, params + [limit, offset], as_dict=True)
        
        # Get total count
        total_count = frappe.db.sql(f"""
            SELECT COUNT(*) as count
            FROM `tabOne Donor Agency Proposal`
            WHERE {where_clause}
        """, params, as_dict=True)[0].count
        
        return {
            "data": proposals_list,
            "total": total_count,
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        frappe.log_error(f"Error getting proposals list: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_agencies_list(filters=None, limit=20, offset=0):
    """Get list of donor agencies"""
    try:
        if filters:
            filters = json.loads(filters)
        else:
            filters = {}
        
        # Build the query
        conditions = []
        params = []
        
        if filters.get('search'):
            conditions.append("(agency_name LIKE %s OR description LIKE %s)")
            search_term = f"%{filters['search']}%"
            params.extend([search_term, search_term])
        
        if filters.get('country'):
            conditions.append("country = %s")
            params.append(filters['country'])
        
        if filters.get('funding_range'):
            conditions.append("typical_funding_range = %s")
            params.append(filters['funding_range'])
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        # Get agencies
        agencies_list = frappe.db.sql(f"""
            SELECT 
                name,
                agency_name,
                description,
                country,
                website,
                typical_funding_range,
                focus_areas,
                created,
                modified
            FROM `tabOne Donor Agency`
            WHERE {where_clause}
            ORDER BY agency_name
            LIMIT %s OFFSET %s
        """, params + [limit, offset], as_dict=True)
        
        # Get total count
        total_count = frappe.db.sql(f"""
            SELECT COUNT(*) as count
            FROM `tabOne Donor Agency`
            WHERE {where_clause}
        """, params, as_dict=True)[0].count
        
        return {
            "data": agencies_list,
            "total": total_count,
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        frappe.log_error(f"Error getting agencies list: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        # Get correspondence stats
        correspondence_stats = frappe.db.sql("""
            SELECT 
                status,
                COUNT(*) as count
            FROM `tabOne Donor Agency Correspondence`
            GROUP BY status
        """, as_dict=True)
        
        # Get proposal stats
        proposal_stats = frappe.db.sql("""
            SELECT 
                status,
                COUNT(*) as count
            FROM `tabOne Donor Agency Proposal`
            GROUP BY status
        """, as_dict=True)
        
        # Get total counts
        total_correspondence = frappe.db.sql("SELECT COUNT(*) as count FROM `tabOne Donor Agency Correspondence`", as_dict=True)[0].count
        total_proposals = frappe.db.sql("SELECT COUNT(*) as count FROM `tabOne Donor Agency Proposal`", as_dict=True)[0].count
        total_agencies = frappe.db.sql("SELECT COUNT(*) as count FROM `tabOne Donor Agency`", as_dict=True)[0].count
        
        return {
            "correspondence_stats": correspondence_stats,
            "proposal_stats": proposal_stats,
            "totals": {
                "correspondence": total_correspondence,
                "proposals": total_proposals,
                "agencies": total_agencies
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Error getting dashboard stats: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_communication_trends():
    """Get communication trends for charts"""
    try:
        # Get trends for last 6 months
        trends = frappe.db.sql("""
            SELECT 
                DATE_FORMAT(created, '%Y-%m') as month,
                correspondence_type,
                COUNT(*) as count
            FROM `tabOne Donor Agency Correspondence`
            WHERE created >= DATE_SUB(NOW(), INTERVAL 6 MONTH)
            GROUP BY DATE_FORMAT(created, '%Y-%m'), correspondence_type
            ORDER BY month
        """, as_dict=True)
        
        return {"trends": trends}
        
    except Exception as e:
        frappe.log_error(f"Error getting communication trends: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_proposal_success_rate():
    """Get proposal success rate analytics"""
    try:
        success_data = frappe.db.sql("""
            SELECT 
                DATE_FORMAT(created, '%Y-%m') as month,
                COUNT(*) as total,
                COUNT(CASE WHEN status = 'Approved' THEN 1 END) as approved
            FROM `tabOne Donor Agency Proposal`
            WHERE created >= DATE_SUB(NOW(), INTERVAL 6 MONTH)
            GROUP BY DATE_FORMAT(created, '%Y-%m')
            ORDER BY month
        """, as_dict=True)
        
        return {"success_data": success_data}
        
    except Exception as e:
        frappe.log_error(f"Error getting proposal success rate: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def get_email_templates(category=None):
    """Get email templates"""
    try:
        filters = {"is_active": 1}
        if category and category != "all":
            filters["template_category"] = category
        
        templates = frappe.get_all(
            "Email Template",
            filters=filters,
            fields=["name", "template_name", "template_category", "subject_template", "body_template", "available_variables"],
            order_by="template_name"
        )
        
        return {"templates": templates}
        
    except Exception as e:
        frappe.log_error(f"Error getting email templates: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def process_email_template(template_name, variables=None):
    """Process email template with variables"""
    try:
        if isinstance(variables, str):
            variables = json.loads(variables)
        
        template = frappe.get_doc("Email Template", template_name)
        result = template.process_template(variables)
        
        return result
        
    except Exception as e:
        frappe.log_error(f"Error processing email template: {str(e)}")
        return {"error": str(e)}


@frappe.whitelist(allow_guest=True)
def create_system_templates():
    """Create default system templates"""
    try:
        from one_school_app.doctype.email_template.email_template import create_system_templates
        result = create_system_templates()
        return {"message": result}
        
    except Exception as e:
        frappe.log_error(f"Error creating system templates: {str(e)}")
        return {"error": str(e)}

