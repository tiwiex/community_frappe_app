import frappe
from frappe import _

def get_context(context):
    # Get the meeting name from the URL
    meeting_name = frappe.form_dict.get('name')
    
    if not meeting_name:
        frappe.throw(_("Meeting not found"), frappe.DoesNotExistError)
    
    # Get the meeting document
    try:
        meeting = frappe.get_doc("Community Meetings", meeting_name)
    except frappe.DoesNotExistError:
        frappe.throw(_("Meeting not found"), frappe.DoesNotExistError)
    
    
    # Get related meetings
    related_meetings = frappe.get_all("Community Meetings", 
        filters={"name": ["!=", meeting_name], "meeting_type": meeting.meeting_type}, 
        fields=["name", "meeting_title", "meeting_date"], 
        order_by="meeting_date desc", 
        limit=3)
    
    # Get meeting attachments
    try:
        attachments = frappe.get_all("Community Meeting Attachment", 
            filters={"parent": meeting_name}, 
            fields=["attachment_name", "attachment_file"])
    except Exception:
        # If the table doesn't exist yet, return empty list
        attachments = []
    
    context.meeting = meeting
    context.related_meetings = related_meetings
    context.attachments = attachments
    context.title = meeting.meeting_title

