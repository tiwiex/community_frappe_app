import frappe

def get_context(context):
    context.no_cache = 1
    name = frappe.form_dict.name
    context.doc = frappe.get_doc("News", name)
    # Explicitly set the template path
    #context.template = "templates/news_article.html" 
