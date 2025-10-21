import frappe

def get_context(context):
    context.schools = frappe.get_all('School', 
        fields=['name', 'school_name', 'address'],
        order_by='school_name'
    )
