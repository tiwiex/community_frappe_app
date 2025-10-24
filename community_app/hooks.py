app_name = "community_app"
app_title = "Community App"
app_publisher = "Taiwo Akinosho"
app_description = "Community App"
app_email = "tiwiex@yahoo.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "community_app",
# 		"logo": "/assets/community_app/logo.png",
# 		"title": "Community App",
# 		"route": "/community_app",
# 		"has_permission": "community_app.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/community_app/css/community_app.css"
# app_include_js = "/assets/community_app/js/community_app.js"

# include js, css files in header of web template
# web_include_css = "/assets/community_app/css/community_app.css"
# web_include_js = "/assets/community_app/js/community_app.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "community_app/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "community_app/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "community_app.utils.jinja_methods",
# 	"filters": "community_app.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "community_app.install.before_install"
# after_install = "community_app.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "community_app.uninstall.before_uninstall"
# after_uninstall = "community_app.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "community_app.utils.before_app_install"
# after_app_install = "community_app.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "community_app.utils.before_app_uninstall"
# after_app_uninstall = "community_app.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "community_app.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"community_app.tasks.all"
# 	],
# 	"daily": [
# 		"community_app.tasks.daily"
# 	],
# 	"hourly": [
# 		"community_app.tasks.hourly"
# 	],
# 	"weekly": [
# 		"community_app.tasks.weekly"
# 	],
# 	"monthly": [
# 		"community_app.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "community_app.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "community_app.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "community_app.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["community_app.utils.before_request"]
# after_request = ["community_app.utils.after_request"]

# Job Events
# ----------
# before_job = ["community_app.utils.before_job"]
# after_job = ["community_app.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"community_app.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Website Routes
# --------------
website_route_rules = [
	{"from_route": "/meetings/<name>", "to_route": "meeting_detail"},
	{"from_route": "/events/<name>", "to_route": "event_detail"}
]

# API Whitelist
# -------------

# Whitelisted API methods for external access
api_whitelist = [
    "community_app.www.api.download_meeting_pdf",
    "community_app.www.api.submit_rsvp"
]

