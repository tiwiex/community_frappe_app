# API Reference - Donor Agency Management System

## Overview

This document provides a comprehensive reference for all API endpoints available in the Donor Agency Management System. All endpoints are whitelisted and can be called from the frontend or external systems.

## Base URL

All API endpoints are relative to your Frappe site:
```
https://your-site.com/api/method/one_app.one_school_app.doctype.{doctype}.{method}
```

## Authentication

All API calls require authentication. Include the session ID in your requests:
```javascript
headers: {
    'X-Frappe-CSRF-Token': frappe.csrf_token,
    'Content-Type': 'application/json'
}
```

## Donor Agency APIs

### Get Donor Agencies by Focus

**Endpoint**: `get_donor_agencies_by_focus`

**Description**: Retrieve donor agencies filtered by funding focus area

**Parameters**:
- `focus_area` (string, required): The funding focus area to filter by

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency.one_donor_agency.get_donor_agencies_by_focus',
    args: {
        focus_area: 'Education'
    },
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
[
    {
        "name": "UNESCO Nigeria",
        "agency_name": "UNESCO Nigeria",
        "agency_type": "International NGO",
        "funding_range": "₦5,000,000 - ₦10,000,000",
        "contact_person": "Dr. Ydo Yao",
        "email": "y.yao@unesco.org"
    }
]
```

### Get High Priority Agencies

**Endpoint**: `get_high_priority_agencies`

**Description**: Retrieve all high priority donor agencies

**Parameters**: None

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency.one_donor_agency.get_high_priority_agencies',
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
[
    {
        "name": "UNESCO Nigeria",
        "agency_name": "UNESCO Nigeria",
        "agency_type": "International NGO",
        "contact_person": "Dr. Ydo Yao",
        "email": "y.yao@unesco.org",
        "next_follow_up": "2024-12-26"
    }
]
```

### Get Agencies Due for Follow-up

**Endpoint**: `get_agencies_due_for_follow_up`

**Description**: Retrieve agencies that are due for follow-up

**Parameters**: None

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency.one_donor_agency.get_agencies_due_for_follow_up',
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
[
    {
        "name": "UNESCO Nigeria",
        "agency_name": "UNESCO Nigeria",
        "contact_person": "Dr. Ydo Yao",
        "email": "y.yao@unesco.org",
        "next_follow_up": "2024-12-19"
    }
]
```

## Correspondence APIs

### Create Initial Contact

**Endpoint**: `create_initial_contact`

**Description**: Create initial contact correspondence with a donor agency

**Parameters**:
- `donor_agency` (string, required): Name of the donor agency
- `subject` (string, required): Subject of the correspondence
- `content` (string, required): Content of the correspondence
- `contact_person` (string, optional): Contact person name
- `email` (string, optional): Contact email address

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_correspondence.one_donor_agency_correspondence.create_initial_contact',
    args: {
        donor_agency: 'UNESCO Nigeria',
        subject: 'Introduction - Partnership Opportunity',
        content: 'Dear Dr. Ydo Yao, I hope this email finds you well...',
        contact_person: 'Dr. Ydo Yao',
        email: 'y.yao@unesco.org'
    },
    callback: function(r) {
        console.log('Correspondence created:', r.message);
    }
});
```

**Response**:
```json
"UNESCO Nigeria - Introduction - Partnership Opportunity"
```

### Get Correspondence Summary

**Endpoint**: `get_correspondence_summary`

**Description**: Get correspondence summary for a specific donor agency

**Parameters**:
- `donor_agency` (string, required): Name of the donor agency

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_correspondence.one_donor_agency_correspondence.get_correspondence_summary',
    args: {
        donor_agency: 'UNESCO Nigeria'
    },
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
{
    "total": 5,
    "by_type": {
        "Initial Contact": 2,
        "Follow-up": 2,
        "Proposal Submission": 1
    },
    "by_status": {
        "Sent": 3,
        "Replied": 2
    },
    "recent": [
        {
            "name": "UNESCO Nigeria - Follow-up Discussion",
            "subject": "Follow-up Discussion",
            "correspondence_type": "Follow-up",
            "status": "Replied",
            "created": "2024-12-19 10:30:00"
        }
    ]
}
```

### Get Due Follow-ups

**Endpoint**: `get_due_follow_ups`

**Description**: Get correspondences that are due for follow-up

**Parameters**: None

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_correspondence.one_donor_agency_correspondence.get_due_follow_ups',
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
[
    {
        "name": "UNESCO Nigeria - Initial Contact",
        "donor_agency": "UNESCO Nigeria",
        "subject": "Initial Contact",
        "follow_up_date": "2024-12-19",
        "assigned_to": "Administrator"
    }
]
```

### Get Email Templates

**Endpoint**: `get_email_templates`

**Description**: Get available email templates for correspondence

**Parameters**: None

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_correspondence.one_donor_agency_correspondence.get_email_templates',
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
[
    {
        "name": "Initial Contact",
        "subject": "Introduction - One School Initiative Partnership Opportunity",
        "content": "Dear {contact_person}, I hope this email finds you well..."
    },
    {
        "name": "Follow-up",
        "subject": "Follow-up: Partnership Discussion - One School Initiative",
        "content": "Dear {contact_person}, I hope you are doing well..."
    },
    {
        "name": "Thank You",
        "subject": "Thank You - One School Initiative",
        "content": "Dear {contact_person}, Thank you for taking the time..."
    }
]
```

## Proposal APIs

### Get Proposal Dashboard

**Endpoint**: `get_proposal_dashboard`

**Description**: Get proposal dashboard data with statistics and recent activity

**Parameters**: None

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_proposal.one_donor_agency_proposal.get_proposal_dashboard',
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
{
    "total_proposals": 10,
    "by_status": {
        "Draft": 3,
        "Submitted": 4,
        "Under Review": 2,
        "Approved": 1
    },
    "by_priority": {
        "High": 5,
        "Medium": 3,
        "Low": 2
    },
    "upcoming_deadlines": [
        {
            "name": "Education Infrastructure Proposal",
            "title": "Education Infrastructure Proposal",
            "donor_agency": "UNESCO Nigeria",
            "deadline": "2024-12-25",
            "days_remaining": 6
        }
    ],
    "recent_activity": [
        {
            "name": "Teacher Training Proposal",
            "title": "Teacher Training Proposal",
            "donor_agency": "UNICEF Nigeria",
            "status": "Submitted",
            "requested_amount": 5000000,
            "currency": "NGN (Naira)"
        }
    ]
}
```

### Get Proposals by Agency

**Endpoint**: `get_proposals_by_agency`

**Description**: Get all proposals for a specific donor agency

**Parameters**:
- `donor_agency` (string, required): Name of the donor agency

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_proposal.one_donor_agency_proposal.get_proposals_by_agency',
    args: {
        donor_agency: 'UNESCO Nigeria'
    },
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
[
    {
        "name": "Education Infrastructure Proposal",
        "proposal_title": "Education Infrastructure Proposal",
        "status": "Submitted",
        "requested_amount": 10000000,
        "currency": "NGN (Naira)",
        "deadline": "2024-12-25",
        "outcome": "Pending"
    }
]
```

### Create Proposal from Template

**Endpoint**: `create_proposal_from_template`

**Description**: Create a new proposal from a predefined template

**Parameters**:
- `template_name` (string, required): Name of the template to use
- `donor_agency` (string, required): Name of the donor agency
- `project_name` (string, required): Name of the project

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_proposal.one_donor_agency_proposal.create_proposal_from_template',
    args: {
        template_name: 'education_infrastructure',
        donor_agency: 'UNESCO Nigeria',
        project_name: 'School Building Project'
    },
    callback: function(r) {
        console.log('Proposal created:', r.message);
    }
});
```

**Response**:
```json
"School Building Project - Project Proposal"
```

### Get Proposal Templates

**Endpoint**: `get_proposal_templates`

**Description**: Get available proposal templates

**Parameters**: None

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_proposal.one_donor_agency_proposal.get_proposal_templates',
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
[
    {
        "name": "education_infrastructure",
        "title": "Education Infrastructure Development",
        "description": "Template for school infrastructure projects"
    },
    {
        "name": "teacher_training",
        "title": "Teacher Training Program",
        "description": "Template for teacher capacity building projects"
    },
    {
        "name": "student_support",
        "title": "Student Support Program",
        "description": "Template for student support and scholarship projects"
    }
]
```

## Workflow APIs

### Create Initial Contact Workflow

**Endpoint**: `create_initial_contact_workflow`

**Description**: Create a complete initial contact workflow for a donor agency

**Parameters**:
- `donor_agency` (string, required): Name of the donor agency

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_workflow.one_donor_agency_workflow.create_initial_contact_workflow',
    args: {
        donor_agency: 'UNESCO Nigeria'
    },
    callback: function(r) {
        console.log('Workflow created:', r.message);
    }
});
```

**Response**:
```json
"UNESCO Nigeria - Introduction - One School Initiative Partnership Opportunity"
```

### Create Follow-up Workflow

**Endpoint**: `create_follow_up_workflow`

**Description**: Create a follow-up workflow for a donor agency

**Parameters**:
- `donor_agency` (string, required): Name of the donor agency
- `correspondence_id` (string, optional): ID of the correspondence to follow up on

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_workflow.one_donor_agency_workflow.create_follow_up_workflow',
    args: {
        donor_agency: 'UNESCO Nigeria',
        correspondence_id: 'UNESCO Nigeria - Initial Contact'
    },
    callback: function(r) {
        console.log('Follow-up workflow created:', r.message);
    }
});
```

**Response**:
```json
"UNESCO Nigeria - Follow-up: Partnership Discussion - One School Initiative"
```

### Create Proposal Workflow

**Endpoint**: `create_proposal_workflow`

**Description**: Create a complete proposal workflow for a donor agency

**Parameters**:
- `donor_agency` (string, required): Name of the donor agency
- `proposal_title` (string, required): Title of the proposal
- `requested_amount` (number, required): Amount being requested

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_workflow.one_donor_agency_workflow.create_proposal_workflow',
    args: {
        donor_agency: 'UNESCO Nigeria',
        proposal_title: 'Education Infrastructure Development',
        requested_amount: 10000000
    },
    callback: function(r) {
        console.log('Proposal workflow created:', r.message);
    }
});
```

**Response**:
```json
{
    "proposal": "Education Infrastructure Development",
    "correspondence": "UNESCO Nigeria - Proposal Submission: Education Infrastructure Development"
}
```

### Get Workflow Dashboard

**Endpoint**: `get_workflow_dashboard`

**Description**: Get comprehensive workflow dashboard data

**Parameters**: None

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_workflow.one_donor_agency_workflow.get_workflow_dashboard',
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
{
    "total_agencies": 25,
    "active_correspondences": 15,
    "pending_follow_ups": 8,
    "active_proposals": 12,
    "upcoming_deadlines": [
        {
            "name": "Education Infrastructure Proposal",
            "title": "Education Infrastructure Proposal",
            "donor_agency": "UNESCO Nigeria",
            "deadline": "2024-12-25",
            "days_remaining": 6
        }
    ],
    "recent_activities": [
        {
            "type": "Correspondence",
            "title": "Introduction - Partnership Opportunity",
            "donor_agency": "UNESCO Nigeria",
            "date": "2024-12-19 10:30:00",
            "correspondence_type": "Initial Contact"
        }
    ]
}
```

### Get Agency Communication Summary

**Endpoint**: `get_agency_communication_summary`

**Description**: Get detailed communication summary for a specific donor agency

**Parameters**:
- `donor_agency` (string, required): Name of the donor agency

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_workflow.one_donor_agency_workflow.get_agency_communication_summary',
    args: {
        donor_agency: 'UNESCO Nigeria'
    },
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
{
    "total_correspondences": 5,
    "total_proposals": 2,
    "correspondence_by_type": {
        "Initial Contact": 2,
        "Follow-up": 2,
        "Proposal Submission": 1
    },
    "correspondence_by_status": {
        "Sent": 3,
        "Replied": 2
    },
    "proposal_by_status": {
        "Submitted": 1,
        "Under Review": 1
    },
    "recent_activities": [
        {
            "type": "Correspondence",
            "title": "Follow-up Discussion",
            "date": "2024-12-19 10:30:00",
            "status": "Replied"
        },
        {
            "type": "Proposal",
            "title": "Education Infrastructure Proposal",
            "date": "Education Infrastructure Proposal",
            "status": "Submitted"
        }
    ]
}
```

### Automate Follow-up Reminders

**Endpoint**: `automate_follow_up_reminders`

**Description**: Automatically create urgent tasks for overdue follow-ups

**Parameters**: None

**Example**:
```javascript
frappe.call({
    method: 'one_app.one_school_app.doctype.one_donor_agency_workflow.one_donor_agency_workflow.automate_follow_up_reminders',
    callback: function(r) {
        console.log(r.message);
    }
});
```

**Response**:
```json
"Created 3 urgent follow-up tasks"
```

## Error Handling

### Common Error Responses

#### 400 Bad Request
```json
{
    "exc_type": "ValidationError",
    "exc": "Please enter a valid email address"
}
```

#### 403 Forbidden
```json
{
    "exc_type": "PermissionError",
    "exc": "You don't have permission to access this resource"
}
```

#### 404 Not Found
```json
{
    "exc_type": "DoesNotExistError",
    "exc": "Donor Agency 'Non-existent Agency' does not exist"
}
```

#### 500 Internal Server Error
```json
{
    "exc_type": "Exception",
    "exc": "An unexpected error occurred"
}
```

### Error Handling Best Practices

1. **Always check for errors**:
```javascript
frappe.call({
    method: 'your.method',
    args: { /* your args */ },
    callback: function(r) {
        if (r.exc) {
            console.error('Error:', r.exc);
            // Handle error
        } else {
            console.log('Success:', r.message);
            // Handle success
        }
    }
});
```

2. **Use try-catch blocks**:
```javascript
try {
    frappe.call({
        method: 'your.method',
        args: { /* your args */ },
        callback: function(r) {
            // Handle response
        }
    });
} catch (error) {
    console.error('Error calling API:', error);
}
```

3. **Validate input parameters**:
```javascript
if (!donor_agency) {
    frappe.msgprint('Please select a donor agency');
    return;
}
```

## Rate Limiting

The system implements rate limiting to prevent abuse:
- **Maximum requests per minute**: 100
- **Maximum requests per hour**: 1000
- **Maximum requests per day**: 10000

If you exceed these limits, you'll receive a 429 Too Many Requests response.

## Caching

Some API responses are cached for performance:
- **Dashboard data**: Cached for 5 minutes
- **Agency lists**: Cached for 10 minutes
- **Template data**: Cached for 1 hour

To force refresh cached data, add `?refresh=1` to your request.

## Versioning

The API is versioned using the Frappe framework versioning system:
- **Current version**: 1.0.0
- **Backward compatibility**: Maintained for at least 2 major versions
- **Deprecation notice**: Provided 6 months before removal

## Support

For API support:
- Check the error messages for specific issues
- Review the technical documentation
- Contact the system administrator
- Create an issue in the repository

---

This API reference provides comprehensive information about all available endpoints. For additional examples and use cases, refer to the main README.md file.
