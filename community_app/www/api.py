# -*- coding: utf-8 -*-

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


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def submit_rsvp():
    """Submit RSVP for an event"""
    
    # Handle CSRF for all users
    frappe.local.flags.ignore_csrf = True
    
    try:
        # Get data from request
        data = frappe.form_dict
        
        # Extract RSVP data
        event_name = data.get('event_name')
        full_name = data.get('full_name')
        email = data.get('email')
        phone = data.get('phone', '')
        rsvp_status = data.get('rsvp_status', 'Yes')
        additional_notes = data.get('additional_notes', '')
        number_of_guests = data.get('number_of_guests', 1)
        
        # Validate required fields
        if not event_name:
            frappe.throw(_("Event name is required"), frappe.ValidationError)
        
        if not full_name:
            frappe.throw(_("Full name is required"), frappe.ValidationError)
        
        if not email:
            frappe.throw(_("Email address is required"), frappe.ValidationError)
        
        # Validate email format
        if not frappe.utils.validate_email_address(email):
            frappe.throw(_("Please enter a valid email address"), frappe.ValidationError)
        
        # Get the event document
        try:
            event = frappe.get_doc("Community Event", event_name)
        except frappe.DoesNotExistError:
            frappe.throw(_("Event not found"), frappe.DoesNotExistError)
        
        # Check if event is still upcoming
        if event.event_date < frappe.utils.getdate(frappe.utils.today()):
            frappe.throw(_("This event has already passed"), frappe.ValidationError)
        
        # Create RSVP record
        rsvp_doc = frappe.get_doc({
            "doctype": "Community Event RSVP",
            "event": event_name,
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "rsvp_status": rsvp_status,
            "number_of_guests": int(number_of_guests) if number_of_guests else 1,
            "additional_notes": additional_notes,
            "rsvp_date": frappe.utils.today(),
            "status": "Confirmed"
        })
        
        rsvp_doc.insert(ignore_permissions=True)
        
        # Send email notification
        try:
            send_rsvp_email_notification(event, rsvp_doc)
        except Exception as e:
            frappe.logger().error(f"Failed to send RSVP email: {str(e)}")
            # Don't fail the RSVP if email fails
        
        return {
            'success': True,
            'message': _('RSVP submitted successfully! You will receive a confirmation email shortly.'),
            'data': {
                'rsvp_id': rsvp_doc.name,
                'event_title': event.event_title,
                'event_date': frappe.utils.format_date(event.event_date),
                'event_time': event.start_time
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error in RSVP submission: {str(e)}")
        frappe.throw(_("Failed to submit RSVP. Please try again."), frappe.ValidationError)


def send_rsvp_email_notification(event, rsvp):
    """Send email notification for RSVP"""
    
    # Get community settings for email configuration
    try:
        community_settings = frappe.get_single("Community Settings")
        from_email = community_settings.community_email or "noreply@oluyole.m2m.com.ng"
        community_name = community_settings.community_name or "Oluyole Estate Extension Youths Association"
    except:
        from_email = "noreply@oluyole.m2m.com.ng"
        community_name = "Oluyole Estate Extension Youths Association"
    
    # Prepare email content
    subject = f"RSVP Confirmation - {event.event_title}"
    
    # Create email template
    email_content = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(45deg, #1e3c72, #2a5298); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
            <h1 style="margin: 0; font-size: 24px;">RSVP Confirmation</h1>
            <p style="margin: 10px 0 0 0; opacity: 0.9;">{community_name}</p>
        </div>
        
        <div style="background: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px;">
            <h2 style="color: #1e3c72; margin-top: 0;">Hello {rsvp.full_name}!</h2>
            
            <p>Thank you for your RSVP to our community event. Here are the details:</p>
            
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #1e3c72;">
                <h3 style="color: #1e3c72; margin-top: 0;">Event Details</h3>
                <p><strong>Event:</strong> {event.event_title}</p>
                <p><strong>Date:</strong> {frappe.utils.format_date(event.event_date)}</p>
                <p><strong>Time:</strong> {event.start_time}</p>
                <p><strong>Location:</strong> {event.location}</p>
                <p><strong>RSVP Status:</strong> {rsvp.rsvp_status}</p>
                <p><strong>Number of Guests:</strong> {rsvp.number_of_guests}</p>
            </div>
            
            {f'<div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0;"><h4 style="color: #1e3c72; margin-top: 0;">Your Notes:</h4><p>{rsvp.additional_notes}</p></div>' if rsvp.additional_notes else ''}
            
            <div style="background: #e3f2fd; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h4 style="color: #1e3c72; margin-top: 0;">Important Information</h4>
                <ul style="margin: 0; padding-left: 20px;">
                    <li>Please arrive on time for the event</li>
                    <li>Bring a valid ID if required</li>
                    <li>Contact the organizer if you have any questions</li>
                </ul>
            </div>
            
            <div style="text-align: center; margin-top: 30px;">
                <p style="color: #666; font-size: 14px;">
                    If you need to make changes to your RSVP, please contact us at 
                    <a href="mailto:{event.organizer_email or 'info@oluyole.m2m.com.ng'}" style="color: #1e3c72;">
                        {event.organizer_email or 'info@oluyole.m2m.com.ng'}
                    </a>
                </p>
            </div>
        </div>
        
        <div style="text-align: center; margin-top: 20px; color: #666; font-size: 12px;">
            <p>This is an automated message from {community_name}</p>
        </div>
    </div>
    """
    
    # Send email to RSVP person
    frappe.sendmail(
        recipients=[rsvp.email],
        sender=from_email,
        subject=subject,
        message=email_content,
        as_markdown=False
    )
    
    # Send notification to organizer
    if event.organizer_email:
        organizer_subject = f"New RSVP for {event.event_title}"
        organizer_content = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <h2 style="color: #1e3c72;">New RSVP Received</h2>
            <p>You have received a new RSVP for your event:</p>
            
            <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="color: #1e3c72; margin-top: 0;">Event: {event.event_title}</h3>
                <p><strong>Date:</strong> {frappe.utils.format_date(event.event_date)} at {event.start_time}</p>
                <p><strong>Location:</strong> {event.location}</p>
            </div>
            
            <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #1e3c72;">
                <h3 style="color: #1e3c72; margin-top: 0;">RSVP Details</h3>
                <p><strong>Name:</strong> {rsvp.full_name}</p>
                <p><strong>Email:</strong> {rsvp.email}</p>
                <p><strong>Phone:</strong> {rsvp.phone or 'Not provided'}</p>
                <p><strong>RSVP Status:</strong> {rsvp.rsvp_status}</p>
                <p><strong>Number of Guests:</strong> {rsvp.number_of_guests}</p>
                {f'<p><strong>Notes:</strong> {rsvp.additional_notes}</p>' if rsvp.additional_notes else ''}
            </div>
        </div>
        """
        
        frappe.sendmail(
            recipients=[event.organizer_email],
            sender=from_email,
            subject=organizer_subject,
            message=organizer_content,
            as_markdown=False
        )
