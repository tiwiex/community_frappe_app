import frappe
from frappe.model.document import Document

class CareUserProfile(Document):
    """Care User Profile doctype for extended user information"""
    
    def before_insert(self):
        """Set creation timestamp"""
        if not self.created_at:
            self.created_at = frappe.utils.now_datetime()
    
    def before_save(self):
        """Set update timestamp"""
        self.updated_at = frappe.utils.now_datetime()
    
    def validate(self):
        """Validate user profile data"""
        if not self.user:
            frappe.throw("User is required")
        
        if not self.first_name:
            frappe.throw("First name is required")
        
        if not self.last_name:
            frappe.throw("Last name is required")
        
        # Validate relationship if provided
        valid_relationships = ['spouse', 'child', 'sibling', 'parent', 'friend', 'caregiver', 'other']
        if self.relationship and self.relationship not in valid_relationships:
            frappe.throw("Invalid relationship value")
        
        # Check for unique user constraint
        if frappe.db.exists("Care User Profile", {"user": self.user}) and not self.is_new():
            existing = frappe.get_doc("Care User Profile", {"user": self.user})
            if existing.name != self.name:
                frappe.throw("A profile already exists for this user")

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
        if frappe.db.exists("Care User Profile", {"user": user_id}):
            profile = frappe.get_doc("Care User Profile", {"user": user_id})
            
            return {
                'success': True,
                'data': {
                    'first_name': profile.first_name,
                    'last_name': profile.last_name,
                    'phone': profile.phone,
                    'relationship': profile.relationship,
                    'created_at': profile.created_at,
                    'updated_at': profile.updated_at
                }
            }
        else:
            return {
                'success': False,
                'message': 'User profile not found'
            }
    
    except Exception as e:
        frappe.logger().error(f"Error getting user profile: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to get user profile: {str(e)}'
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
        
        # Get user profile
        if frappe.db.exists("Care User Profile", {"user": user_id}):
            profile = frappe.get_doc("Care User Profile", {"user": user_id})
        else:
            return {
                'success': False,
                'message': 'User profile not found'
            }
        
        # Update fields
        for key, value in kwargs.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        
        profile.save(ignore_permissions=True)
        
        return {
            'success': True,
            'message': 'Profile updated successfully'
        }
    
    except Exception as e:
        frappe.logger().error(f"Error updating user profile: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to update profile: {str(e)}'
        }

@frappe.whitelist()
def create_user_profile(user_id, profile_data):
    """Create a new user profile"""
    try:
        if not user_id:
            return {
                'success': False,
                'message': 'User ID is required'
            }
        
        # Check if profile already exists
        if frappe.db.exists("Care User Profile", {"user": user_id}):
            return {
                'success': False,
                'message': 'User profile already exists'
            }
        
        # Create new user profile
        profile = frappe.new_doc("Care User Profile")
        profile.user = user_id
        profile.first_name = profile_data.get('first_name', '')
        profile.last_name = profile_data.get('last_name', '')
        profile.phone = profile_data.get('phone', '')
        profile.relationship = profile_data.get('relationship', '')
        
        profile.insert(ignore_permissions=True)
        
        return {
            'success': True,
            'message': 'User profile created successfully',
            'profile_id': profile.name
        }
    
    except Exception as e:
        frappe.logger().error(f"Error creating user profile: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to create user profile: {str(e)}'
        } 