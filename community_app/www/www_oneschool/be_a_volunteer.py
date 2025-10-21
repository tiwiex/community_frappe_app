import frappe

def has_website_permission(doc, ptype, user, verbose=False):
    """
    Permission handler for volunteer submissions
    Args:
        doc: Document object
        ptype: Permission type (create, read, write, delete)
        user: User name
        verbose: Show verbose messages
    Returns:
        bool: True to allow the action
    """
    # Allow all operations for administrators
    if frappe.session.user == "Administrator":
        return True
        
    # For guest/anonymous users, allow create operations
    if ptype == "create":
        return True
        
    # For logged-in users, allow read and create
    if ptype in ["read", "create"]:
        return True
        
    return False