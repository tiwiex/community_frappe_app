import frappe

def get_context(context):
    # Fetch the total income from the database
    total_donation = frappe.db.sql("""
        SELECT SUM(debit) - SUM(credit)
        FROM `tabGL Entry` 
        WHERE account = '4130 - Donations - OSI' 
        AND is_cancelled = 0
    """)[0][0] or 0

    # Convert to a positive value
    total_donation = abs(total_donation)

    # Fetch individual donations
    donations = frappe.get_all('GL Entry',
        filters={
            'account': '4130 - Donations - OSI',
            'is_cancelled': 0
        },
        fields=['posting_date as date', 'party as donor', 'credit as amount', 'remarks as purpose'],
        order_by='posting_date desc'
    )

    # Debug prints
    frappe.logger().debug(f"Donations data: {donations}")
    
    # Pass values to the template context
    context.total_donation = total_donation
    context.donations = donations
    
    # Add debug context
    context.debug_donations = str(donations)
    context.name = "Tiwiex"
