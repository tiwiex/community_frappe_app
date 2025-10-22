#!/usr/bin/env python3
"""
Setup script for Admin Dashboard
Assigns Care Coordinator role and permissions
"""

import frappe

def setup_admin_dashboard():
    """Setup admin dashboard functionality"""
    
    # Check if Care Coordinator role exists
    if not frappe.db.exists("Role", "Care Coordinator"):
        print("Care Coordinator role does not exist. Please create it in the Frappe desk first.")
        return
    
    print("Care Coordinator role found")
    
    # Assign Care Coordinator role to Administrator if not already assigned
    admin_user = frappe.get_doc("User", "Administrator")
    existing_roles = [role.role for role in admin_user.roles]
    
    if "Care Coordinator" not in existing_roles:
        admin_user.append("roles", {"role": "Care Coordinator"})
        admin_user.save()
        print("Assigned Care Coordinator role to Administrator")
    else:
        print("Administrator already has Care Coordinator role")
    
    # Set up permissions for Care Coordinator role
    setup_permissions()
    
    print("Admin dashboard setup complete!")

def setup_permissions():
    """Setup permissions for Care Coordinator role"""
    
    # Permissions for Care Patient Profile
    if not frappe.db.exists("Custom DocPerm", {"role": "Care Coordinator", "parent": "Care Patient Profile"}):
        perm = frappe.new_doc("Custom DocPerm")
        perm.role = "Care Coordinator"
        perm.parent = "Care Patient Profile"
        perm.read = 1
        perm.write = 1
        perm.create = 1
        perm.delete = 1
        perm.submit = 1
        perm.cancel = 1
        perm.amend = 1
        perm.report = 1
        perm.export = 1
        perm.share = 1
        perm.print_ = 1
        perm.email = 1
        perm.insert()
        print("Added Care Patient Profile permissions for Care Coordinator")
    
    # Permissions for Patient Assessment
    if not frappe.db.exists("Custom DocPerm", {"role": "Care Coordinator", "parent": "Patient Assessment"}):
        perm = frappe.new_doc("Custom DocPerm")
        perm.role = "Care Coordinator"
        perm.parent = "Patient Assessment"
        perm.read = 1
        perm.write = 1
        perm.create = 1
        perm.delete = 1
        perm.submit = 1
        perm.cancel = 1
        perm.amend = 1
        perm.report = 1
        perm.export = 1
        perm.share = 1
        perm.print_ = 1
        perm.email = 1
        perm.insert()
        print("Added Patient Assessment permissions for Care Coordinator")
    
    # Permissions for Care Home
    if not frappe.db.exists("Custom DocPerm", {"role": "Care Coordinator", "parent": "Care Home"}):
        perm = frappe.new_doc("Custom DocPerm")
        perm.role = "Care Coordinator"
        perm.parent = "Care Home"
        perm.read = 1
        perm.write = 1
        perm.create = 1
        perm.delete = 1
        perm.submit = 1
        perm.cancel = 1
        perm.amend = 1
        perm.report = 1
        perm.export = 1
        perm.share = 1
        perm.print_ = 1
        perm.email = 1
        perm.insert()
        print("Added Care Home permissions for Care Coordinator")

if __name__ == "__main__":
    setup_admin_dashboard() 