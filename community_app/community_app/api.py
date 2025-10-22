# -*- coding: utf-8 -*-
"""
Community App API endpoints
"""

import frappe
from frappe import _
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime

@frappe.whitelist(allow_guest=True, methods=["POST"])
def download_meeting_pdf():
    """Download meeting minutes as PDF"""
    
    # Handle CSRF for all users
    frappe.local.flags.ignore_csrf = True
    
    try:
        # Get data from request
        data = frappe.form_dict
        meeting_name = data.get('meeting_name')
        
        if not meeting_name:
            frappe.throw(_("Meeting name is required"), frappe.ValidationError)
        
        # Get the meeting document
        try:
            meeting = frappe.get_doc("Community Meetings", meeting_name)
        except frappe.DoesNotExistError:
            frappe.throw(_("Meeting not found"), frappe.DoesNotExistError)
        
        # Check if meeting is published
        if meeting.status != 'Published':
            frappe.throw(_("This meeting is not published and cannot be downloaded"), frappe.PermissionError)
        
        # Generate PDF content
        try:
            pdf_content = generate_meeting_pdf_content(meeting)
            frappe.logger().info(f"PDF content generated for meeting: {meeting_name}")
        except Exception as e:
            frappe.logger().error(f"Error generating PDF content: {str(e)}")
            frappe.throw(_("Failed to generate PDF"), frappe.ValidationError)
        
        # Set response headers for direct download
        frappe.local.response.filename = f"{meeting.name}_minutes.pdf"
        frappe.local.response.filecontent = pdf_content
        frappe.local.response.type = "download"
        frappe.local.response.display_content_as = "attachment"
        
        return {
            'success': True,
            'data': {
                'filename': f"{meeting.name}_minutes.pdf",
                'meeting_title': meeting.meeting_title
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error in meeting PDF download: {str(e)}")
        frappe.throw(_("Failed to download PDF"), frappe.ValidationError)

def generate_meeting_pdf_content(meeting):
    """Generate PDF content for meeting minutes using ReportLab"""
    
    # Create a BytesIO buffer to hold the PDF
    buffer = io.BytesIO()
    
    # Create the PDF document
    doc = SimpleDocTemplate(buffer, pagesize=A4, 
                          rightMargin=72, leftMargin=72, 
                          topMargin=72, bottomMargin=18)
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,  # Center alignment
        textColor=colors.darkblue
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        textColor=colors.darkblue
    )
    
    # Build the content
    story = []
    
    # Title
    story.append(Paragraph("MEETING MINUTES", title_style))
    story.append(Spacer(1, 12))
    
    # Meeting Information Table
    meeting_info = [
        ['Meeting Title:', meeting.meeting_title],
        ['Date:', frappe.utils.format_date(meeting.meeting_date)],
        ['Time:', meeting.meeting_time],
        ['Type:', meeting.meeting_type],
        ['Status:', meeting.status],
        ['Presiding Officer:', meeting.presiding_officer or 'Not specified'],
        ['Total Attendees:', str(meeting.total_attendees) if meeting.total_attendees else 'Not specified']
    ]
    
    if meeting.meeting_location:
        location_name = frappe.db.get_value("Community Location", meeting.meeting_location, "location_name")
        meeting_info.append(['Location:', location_name or meeting.meeting_location])
    
    # Create table
    meeting_table = Table(meeting_info, colWidths=[2*inch, 4*inch])
    meeting_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (1, 0), (1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(meeting_table)
    story.append(Spacer(1, 20))
    
    # Meeting Agenda
    if meeting.meeting_agenda:
        story.append(Paragraph("AGENDA", heading_style))
        story.append(Paragraph(meeting.meeting_agenda.replace('\n', '<br/>'), styles['Normal']))
        story.append(Spacer(1, 20))
    
    # Meeting Minutes
    if meeting.meeting_minutes:
        story.append(Paragraph("MEETING MINUTES", heading_style))
        story.append(Paragraph(meeting.meeting_minutes.replace('\n', '<br/>'), styles['Normal']))
        story.append(Spacer(1, 20))
    
    # Action Items
    if meeting.action_items:
        story.append(Paragraph("ACTION ITEMS", heading_style))
        story.append(Paragraph(meeting.action_items.replace('\n', '<br/>'), styles['Normal']))
        story.append(Spacer(1, 20))
    
    # Next Meeting
    if meeting.next_meeting_date:
        story.append(Paragraph("NEXT MEETING", heading_style))
        story.append(Paragraph(f"Next meeting scheduled for: {frappe.utils.format_date(meeting.next_meeting_date)}", styles['Normal']))
        story.append(Spacer(1, 20))
    
    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph(f"Generated on: {frappe.utils.format_datetime(frappe.utils.now())}", 
                          ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, alignment=1)))
    story.append(Paragraph(f"Community: Oluyole Estate Extension Youths Association", 
                          ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, alignment=1)))
    
    # Build PDF
    doc.build(story)
    
    # Get the PDF content
    pdf_content = buffer.getvalue()
    buffer.close()
    
    return pdf_content
