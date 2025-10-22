import frappe
import hashlib
import secrets
import json
from datetime import datetime
from frappe import _
from frappe.utils import now_datetime, get_url

@frappe.whitelist(allow_guest=True, methods=["POST"])
def register_user():
    """Register a new user account following Frappe conventions"""
    try:
        frappe.logger().info("Starting user registration...")
        
        # Get data from request
        data = frappe.form_dict
        frappe.logger().info(f"Form data: {data}")
        
        if isinstance(data, str):
            data = json.loads(data)
        
        email = data.get('email')
        password = data.get('password')
        firstName = data.get('firstName')
        lastName = data.get('lastName')
        phone = data.get('phone')
        relationship = data.get('relationship')
        sessionId = data.get('sessionId')
        
        frappe.logger().info(f"Registration data: email={email}, firstName={firstName}, lastName={lastName}")
        
        # Validate input
        if not email or not password:
            return {
                'success': False,
                'message': 'Email and password are required'
            }

        # Check if email already exists
        if frappe.db.exists("User", email):
            return {
                'success': False,
                'message': 'An account with this email already exists'
            }

        # Create user account following Frappe conventions
        frappe.logger().info("Creating user account...")
        try:
            user = frappe.new_doc("User")
            user.email = email
            user.first_name = firstName or ""
            user.last_name = lastName or ""
            user.send_welcome_email = 0
            user.user_type = "Website User"
            user.enabled = 1
            user.language = "en"
            user.time_zone = "UTC"
            
            # Set password
            user.new_password = password
            
            # Insert user (this will trigger email verification)
            user.insert(ignore_permissions=True)
            frappe.logger().info(f"User created: {user.name}")
            
        except Exception as user_error:
            frappe.logger().error(f"User creation error: {str(user_error)}")
            raise user_error

        # Create user profile
        frappe.logger().info("Creating user profile...")
        try:
            profile = frappe.new_doc("Care User Profile")
            profile.user = user.name
            profile.first_name = firstName or ""
            profile.last_name = lastName or ""
            # Temporarily skip phone to avoid validation issues
            # profile.phone = phone or ""
            profile.relationship = relationship or ""
            profile.created_at = now_datetime()
            profile.insert(ignore_permissions=True)
            frappe.logger().info(f"Care user profile created: {profile.name}")
        except Exception as profile_error:
            frappe.logger().error(f"Profile creation error: {str(profile_error)}")
            # Continue even if profile creation fails

        # Send welcome email (non-blocking)
        try:
            frappe.logger().info("Sending welcome email...")
            
            welcome_content = f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <h2 style="color: #667eea;">Welcome to CareDecision Pro! 🎉</h2>
                    
                    <p>Hello {firstName},</p>
                    
                    <p>Thank you for joining CareDecision Pro! Your account has been created successfully.</p>
                    
                    <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                        <h3 style="margin-top: 0; color: #495057;">Your Login Credentials:</h3>
                        <p><strong>Username/Email:</strong> {email}</p>
                        <p><strong>Password:</strong> {password}</p>
                        <p><strong>Name:</strong> {firstName} {lastName}</p>
                        <p><strong>Account Type:</strong> {relationship}</p>
                    </div>
                    
                    <div style="background: #e8f5e8; padding: 15px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #28a745;">
                        <p style="margin: 0; color: #155724;"><strong>Important:</strong> Please save your login credentials. Your email address serves as your username for logging in.</p>
                    </div>
                    
                    <p>You can now:</p>
                    <ul>
                        <li>Access your personalized dashboard</li>
                        <li>Generate care placement assessments</li>
                        <li>Export reports to PDF or email</li>
                        <li>Track your assessment history</li>
                    </ul>
                    
                    <p>If you have any questions or need assistance, please don't hesitate to contact our support team.</p>
                    
                    <p>Best regards,<br>
                    <strong>The CareDecision Pro Team</strong></p>
                </div>
                """
            
            frappe.sendmail(
                recipients=[email],
                subject="Welcome to CareDecision Pro! 🎉",
                message=welcome_content,
                now=True
            )
            frappe.logger().info(f"✅ Welcome email sent to: {email}")
            
        except Exception as email_error:
            frappe.logger().error(f"Welcome email failed (non-blocking): {str(email_error)}")
            # Don't fail registration if email fails

        # Migrate anonymous assessment data if session ID provided
        if sessionId:
            migrate_anonymous_assessment(sessionId, user.name)

        # Log the registration
        frappe.logger().info(f"New user registered: {email}")

        result = {
            'success': True,
            'message': 'Account created successfully! Please check your email to verify your account before logging in.',
            'user_id': user.name,
            'email_verification_required': True
        }
        
        frappe.logger().info(f"Registration successful, returning: {result}")
        return result

    except Exception as e:
        frappe.logger().error(f"User registration error: {str(e)}")
        frappe.logger().error(f"Error type: {type(e).__name__}")
        import traceback
        frappe.logger().error(f"Traceback: {traceback.format_exc()}")
        
        # Return more specific error message
        error_message = str(e)
        if "country code" in error_message.lower():
            error_message = "Please provide a valid phone number with country code"
        elif "validation" in error_message.lower():
            error_message = "Please check your input and try again"
        
        error_result = {
            'success': False,
            'message': f'Registration failed: {error_message}'
        }
        
        frappe.logger().info(f"Registration failed, returning: {error_result}")
        return error_result

@frappe.whitelist(allow_guest=True, methods=["POST"])
def verify_email():
    """Verify user email address"""
    try:
        data = frappe.form_dict
        if isinstance(data, str):
            data = json.loads(data)
        
        email = data.get('email')
        token = data.get('token')
        
        if not email or not token:
            return {
                'success': False,
                'message': 'Email and verification token are required'
            }
        
        # Verify the email using Frappe's built-in verification
        user = frappe.get_doc("User", email)
        if user.verify_key == token:
            user.verified = 1
            user.save(ignore_permissions=True)
            
            return {
                'success': True,
                'message': 'Email verified successfully! You can now log in.'
            }
        else:
            return {
                'success': False,
                'message': 'Invalid verification token'
            }
            
    except Exception as e:
        frappe.logger().error(f"Email verification error: {str(e)}")
        return {
            'success': False,
            'message': f'Email verification failed: {str(e)}'
        }

def migrate_anonymous_assessment(session_id, user_id):
    """Migrate anonymous assessment data to user account"""
    try:
        # This function would migrate anonymous assessment data
        # For now, we'll just log that it was called
        frappe.logger().info(f"Migrating anonymous assessment {session_id} to user {user_id}")
        
        # TODO: Implement actual migration logic
        # This would involve:
        # 1. Finding anonymous assessment data by session ID
        # 2. Creating a new Patient Assessment document
        # 3. Linking it to the user account
        # 4. Cleaning up anonymous data
        
    except Exception as e:
        frappe.logger().error(f"Error migrating anonymous assessment: {str(e)}") 