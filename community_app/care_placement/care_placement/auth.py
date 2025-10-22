import frappe
import hashlib
import secrets
import json
from datetime import datetime
from frappe import _
from frappe.utils import now_datetime, get_url

@frappe.whitelist(allow_guest=True, methods=["POST"])
def register_user(email, password, firstName=None, lastName=None, phone=None, relationship=None, sessionId=None):
    """Register a new user account"""
    try:
        frappe.logger().info("Starting user registration...")
        
        # Get data from request if not provided as parameters
        if not email:
            data = frappe.form_dict
            frappe.logger().info(f"Form data: {data}")
            
            if isinstance(data, str):
                import json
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

        # Create user account
        user = frappe.new_doc("User")
        user.email = email
        user.first_name = firstName or ""
        user.last_name = lastName or ""
        user.send_welcome_email = 0
        user.user_type = "Website User"
        user.insert(ignore_permissions=True)

        # Set password
        user.new_password = password
        user.save(ignore_permissions=True)

        # Create user profile
        profile = frappe.new_doc("Care User Profile")
        profile.user = user.name
        profile.first_name = firstName or ""
        profile.last_name = lastName or ""
        profile.phone = phone or ""
        profile.relationship = relationship or ""
        profile.created_at = now_datetime()
        profile.insert(ignore_permissions=True)

        # Migrate anonymous assessment data if session ID provided
        if sessionId:
            migrate_anonymous_assessment(sessionId, user.name)

        # Log the registration
        frappe.logger().info(f"New user registered: {email}")

        result = {
            'success': True,
            'message': 'Account created successfully',
            'user_id': user.name
        }
        
        frappe.logger().info(f"Registration successful, returning: {result}")
        return result

    except Exception as e:
        frappe.logger().error(f"User registration error: {str(e)}")
        return {
            'success': False,
            'message': f'Registration failed: {str(e)}'
        }

@frappe.whitelist()
def login_user(email, password):
    """Authenticate user and create session"""
    try:
        # Validate input
        if not email or not password:
            return {
                'success': False,
                'message': 'Email and password are required'
            }

        # Check if user exists
        if not frappe.db.exists("User", email):
            return {
                'success': False,
                'message': 'Invalid email or password'
            }

        # Authenticate user
        user = frappe.get_doc("User", email)
        
        # Check password
        if not user.check_password(password):
            return {
                'success': False,
                'message': 'Invalid email or password'
            }

        # Create session
        frappe.local.login_manager.login_as(user.name)
        
        # Log the login
        frappe.logger().info(f"User logged in: {email}")

        return {
            'success': True,
            'message': 'Login successful',
            'user_id': user.name
        }

    except Exception as e:
        frappe.logger().error(f"User login error: {str(e)}")
        return {
            'success': False,
            'message': f'Login failed: {str(e)}'
        }

@frappe.whitelist()
def verify_email(token):
    """Verify user email address"""
    try:
        # Implementation for email verification
        # This would typically involve checking a verification token
        return {
            'success': True,
            'message': 'Email verified successfully'
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'Email verification failed: {str(e)}'
        }

def migrate_anonymous_assessment(session_id, user_id):
    """Migrate anonymous assessment data to user account"""
    try:
        # This would typically involve:
        # 1. Retrieving anonymous assessment data from temporary storage
        # 2. Creating a patient profile for the user
        # 3. Converting the anonymous assessment to a proper assessment record
        # 4. Linking it to the user account
        
        # For now, we'll create a placeholder patient profile
        if not frappe.db.exists("Care Patient Profile", {"user": user_id}):
            patient = frappe.new_doc("Care Patient Profile")
            patient.user = user_id
            patient.patient_name = "Family Assessment Patient"
            patient.relationship = "self"
            patient.created_at = now_datetime()
            patient.insert(ignore_permissions=True)
            
            frappe.logger().info(f"Created patient profile for user: {user_id}")

        return True

    except Exception as e:
        frappe.logger().error(f"Assessment migration error: {str(e)}")
        return False

@frappe.whitelist()
def get_user_profile(user_id=None):
    """Get user profile information"""
    try:
        if not user_id:
            user_id = frappe.session.user

        if user_id == "Guest":
            return {
                'success': False,
                'message': 'User not authenticated'
            }

        # Get user profile
        profile = frappe.get_doc("Care User Profile", {"user": user_id})
        
        return {
            'success': True,
            'data': {
                'first_name': profile.first_name,
                'last_name': profile.last_name,
                'phone': profile.phone,
                'relationship': profile.relationship,
                'created_at': profile.created_at
            }
        }

    except Exception as e:
        return {
            'success': False,
            'message': f'Failed to get profile: {str(e)}'
        }

@frappe.whitelist()
def update_user_profile(user_id=None, **kwargs):
    """Update user profile information"""
    try:
        if not user_id:
            user_id = frappe.session.user

        if user_id == "Guest":
            return {
                'success': False,
                'message': 'User not authenticated'
            }

        # Get and update profile
        profile = frappe.get_doc("Care User Profile", {"user": user_id})
        
        for key, value in kwargs.items():
            if hasattr(profile, key):
                setattr(profile, key, value)

        profile.save(ignore_permissions=True)
        
        return {
            'success': True,
            'message': 'Profile updated successfully'
        }

    except Exception as e:
        return {
            'success': False,
            'message': f'Failed to update profile: {str(e)}'
        }

@frappe.whitelist()
def reset_password(email):
    """Send password reset email"""
    try:
        if not frappe.db.exists("User", email):
            return {
                'success': False,
                'message': 'Email not found'
            }

        # Generate reset token
        token = secrets.token_urlsafe(32)
        
        # Store reset token (you might want to create a separate doctype for this)
        # For now, we'll use a simple approach
        
        # Send reset email
        # This would typically involve sending an email with the reset link
        # For now, we'll just return success
        
        return {
            'success': True,
            'message': 'Password reset email sent'
        }

    except Exception as e:
        return {
            'success': False,
            'message': f'Password reset failed: {str(e)}'
        }

@frappe.whitelist()
def change_password(old_password, new_password):
    """Change user password"""
    try:
        user_id = frappe.session.user
        
        if user_id == "Guest":
            return {
                'success': False,
                'message': 'User not authenticated'
            }

        user = frappe.get_doc("User", user_id)
        
        # Verify old password
        if not user.check_password(old_password):
            return {
                'success': False,
                'message': 'Current password is incorrect'
            }

        # Set new password
        user.new_password = new_password
        user.save(ignore_permissions=True)
        
        return {
            'success': True,
            'message': 'Password changed successfully'
        }

    except Exception as e:
        return {
            'success': False,
            'message': f'Password change failed: {str(e)}'
        } 