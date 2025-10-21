# Copyright (c) 2024, Tiwiex and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class ContactMessage(Document):
    def after_insert(self):
        self.send_confirmation_email()
        
    def send_confirmation_email(self):
        # Send confirmation email to the sender
        frappe.sendmail(
            recipients=[self.email],
            subject=f"Thank you for contacting One School Initiative - {self.subject}",
            template="contact_confirmation",
            args={
                "name": self.name1,
                "subject": self.subject,
                "message": self.message
            }
        )
        
        # Send notification to admin
        #admin_email = frappe.get_value("Contact Settings", None, "notification_email") or "info@oneschool.org.ng"
        admin_email = "info@oneschool.org.ng"
        frappe.sendmail(
            recipients=[admin_email],
            subject=f"New Contact Form Submission - {self.subject}",
            template="new_contact_notification",
            args={
                "name": self.name1,
                "email": self.email,
                "subject": self.subject,
                "message": self.message
            }
        )

@frappe.whitelist(allow_guest=True)
def submit_contact_form(name, email, subject, message):
    try:
        # Validate input
        if not all([name, email, subject, message]):
            return {
                "status": "error",
                "message": "Please fill in all required fields."
            }
            
        # Create contact message
        contact_message = frappe.get_doc({
            "doctype": "Contact Message",
            "name1": name,
            "email": email,
            "subject": subject,
            "message": message,
            "status": "Pending"
        })
        
        # Insert with debug logging
        frappe.logger().debug(f"Attempting to create Contact Message: {name}, {email}")
        contact_message.insert(ignore_permissions=True)
        frappe.db.commit()
        frappe.logger().debug(f"Successfully created Contact Message: {contact_message.name}")
        
        return {
            "status": "success",
            "message": "Thank you for your message. We will get back to you soon."
        }
        
    except Exception as e:
        frappe.logger().error(f"Contact Form Error: {str(e)}\n{frappe.get_traceback()}")
        return {
            "status": "error",
            "message": "Sorry, there was an error submitting your message. Please try again later."
        }
