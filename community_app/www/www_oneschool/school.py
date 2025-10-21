import frappe

def get_context(context):
    if not frappe.form_dict.name:
        frappe.local.flags.redirect_location = '/schools'
        raise frappe.Redirect
        
    school = frappe.get_doc('School', frappe.form_dict.name)
    context.school = school
