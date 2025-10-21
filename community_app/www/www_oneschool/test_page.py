import frappe

def get_context(context):
    context.no_cache = 1
    # Static content for the test page
    context.message = "This is a test page!"
    # Explicitly set the template path