# Copyright (c) 2024, Oluyole Estate Extension Youths Association and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import now, get_url


def get_context(context):
    context.title = "Contact Us"
    
    # Get community settings
    try:
        context.community_settings = frappe.get_single("Community Settings")
    except:
        context.community_settings = None
    
    # Handle form submission
    if frappe.request.method == "POST":
        handle_contact_form(context)
    
    return context


def handle_contact_form(context):
    """Handle contact form submission"""
    try:
        # Get form data
        name = frappe.form_dict.get('name')
        email = frappe.form_dict.get('email')
        phone = frappe.form_dict.get('phone', '')
        subject = frappe.form_dict.get('subject')
        message = frappe.form_dict.get('message')
        newsletter = frappe.form_dict.get('newsletter')
        
        # Validate required fields
        if not all([name, email, subject, message]):
            frappe.msgprint(_("Please fill in all required fields."), alert=True)
            return
        
        # Create communication record
        communication = frappe.new_doc("Communication")
        communication.communication_type = "Communication"
        communication.communication_medium = "Email"
        communication.sent_or_received = "Received"
        communication.subject = f"Contact Form: {subject}"
        communication.content = f"""
        <h3>Contact Form Submission</h3>
        <p><strong>Name:</strong> {name}</p>
        <p><strong>Email:</strong> {email}</p>
        <p><strong>Phone:</strong> {phone}</p>
        <p><strong>Subject:</strong> {subject}</p>
        <p><strong>Message:</strong></p>
        <p>{message}</p>
        <p><strong>Newsletter Subscription:</strong> {'Yes' if newsletter else 'No'}</p>
        <p><strong>Submitted:</strong> {now()}</p>
        """
        communication.sender = email
        communication.recipients = context.community_settings.contact_email if context.community_settings else "admin@oluyoleyouths.org"
        communication.status = "Open"
        communication.insert()
        communication.save()
        
        # Send email notification
        send_contact_notification(name, email, subject, message, context.community_settings)
        
        # Add newsletter subscription if requested
        if newsletter:
            add_newsletter_subscription(email, name)
        
        frappe.msgprint(_("Thank you for your message! We'll get back to you soon."), alert=True)
        
    except Exception as e:
        frappe.log_error(f"Contact form error: {str(e)}")
        frappe.msgprint(_("Sorry, there was an error processing your request. Please try again."), alert=True)


def send_contact_notification(name, email, subject, message, community_settings):
    """Send email notification to admin"""
    try:
        admin_email = community_settings.contact_email if community_settings else "admin@oluyoleyouths.org"
        
        frappe.sendmail(
            recipients=[admin_email],
            subject=f"New Contact Form Submission: {subject}",
            message=f"""
            <h3>New Contact Form Submission</h3>
            <p><strong>Name:</strong> {name}</p>
            <p><strong>Email:</strong> {email}</p>
            <p><strong>Subject:</strong> {subject}</p>
            <p><strong>Message:</strong></p>
            <p>{message}</p>
            <p><strong>Submitted:</strong> {now()}</p>
            """,
            header=["Contact Form Notification", "green"]
        )
    except Exception as e:
        frappe.log_error(f"Email notification error: {str(e)}")


def add_newsletter_subscription(email, name):
    """Add user to newsletter subscription"""
    try:
        # Check if subscription already exists
        existing = frappe.db.exists("Email Group Member", {
            "email": email,
            "email_group": "Newsletter"
        })
        
        if not existing:
            # Create email group member
            member = frappe.new_doc("Email Group Member")
            member.email_group = "Newsletter"
            member.email = email
            member.user = name
            member.insert()
            member.save()
            
    except Exception as e:
        frappe.log_error(f"Newsletter subscription error: {str(e)}")

