# -*- coding: utf-8 -*-

import frappe
from frappe import _
import json
from frappe.utils import today, now, format_datetime, format_date


@frappe.whitelist(allow_guest=True, methods=["POST"])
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
            "rsvp_date": today(),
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
                'event_date': format_date(event.event_date),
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
                <p><strong>Date:</strong> {format_date(event.event_date)}</p>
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
                <p><strong>Date:</strong> {format_date(event.event_date)} at {event.start_time}</p>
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
