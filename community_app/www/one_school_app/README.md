# One School Initiative - Donor Agency Management System

## Overview

This comprehensive donor agency management system is designed for the One School Initiative NGO to effectively manage relationships with donor agencies, track communications, manage funding proposals, and automate follow-up processes. The system is built on Frappe Framework and provides a complete solution for donor relationship management.

## Table of Contents

- [System Components](#system-components)
- [Installation](#installation)
- [Quick Start Guide](#quick-start-guide)
- [Core Features](#core-features)
- [Workflow Management](#workflow-management)
- [API Documentation](#api-documentation)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## System Components

### 1. One Donor Agency
**Purpose**: Central repository of donor agencies and funding organizations

**Key Features**:
- Complete agency information (contact, address, funding focus)
- Funding range and currency preferences
- Application process and requirements
- Partnership history and success stories
- Priority levels and follow-up tracking
- Featured agency management

**Fields**:
- Basic Info: Agency name, type, contact person, designation
- Contact: Phone, email, website, address
- Funding: Focus areas, funding range, currency, requirements
- Relationship: Partnership history, success stories, notes
- Status: Active/Inactive, priority, follow-up dates

### 2. One Donor Agency Correspondence
**Purpose**: Track all communications with donor agencies

**Key Features**:
- Link to specific donor agencies
- Categorize by type (initial contact, follow-up, proposal, etc.)
- Track communication method (email, phone, meeting)
- Set follow-up reminders
- Attach documents
- Track outcomes and responses

**Fields**:
- Agency: Link to donor agency
- Communication: Type, method, direction, content
- Follow-up: Requirements, dates, assignments
- Status: Draft, Sent, Delivered, Read, Replied, Closed
- Outcome: Response tracking and next actions

### 3. One Donor Agency Proposal
**Purpose**: Manage funding proposals and applications

**Key Features**:
- Link to donor agencies
- Track proposal status and outcomes
- Manage budget breakdown
- Assign team members
- Track deadlines and milestones
- Monitor success rates

**Fields**:
- Proposal: Title, type, project details
- Funding: Requested amount, currency, budget breakdown
- Timeline: Submission, deadline, project dates
- Team: Project manager, team members
- Documents: Proposal files, supporting documents
- Status: Draft, Submitted, Under Review, Approved, Rejected

### 4. Supporting Child Tables
- **Correspondence Attachments**: File management for communications
- **Proposal Budget**: Detailed financial breakdown
- **Proposal Team**: Team member assignments and roles
- **Proposal Documents**: Supporting file management
- **Proposal Correspondence**: Link proposals to communications

## Installation

### Prerequisites
- Frappe Framework installed
- One School Initiative app installed
- Python 3.6+
- MySQL/MariaDB database

### Installation Steps

1. **Navigate to your Frappe bench**:
   ```bash
   cd /home/frappe/frappe-bench
   ```

2. **Install the DocTypes**:
   ```bash
   bench --site oneschool.org.ng migrate
   ```

3. **Import sample data**:
   ```bash
   bench --site oneschool.org.ng execute one_app.one_school_app.doctype.one_donor_agency.import_sample_data.create_sample_data
   ```

4. **Import global donor agencies**:
   ```bash
   bench --site oneschool.org.ng execute one_app.one_school_app.doctype.one_donor_agency.import_sample_data.import_global_donors
   ```

5. **Set up email integration** (optional):
   - Configure SMTP settings in Frappe
   - Test email functionality

## Quick Start Guide

### 1. Access the System
- Login to your Frappe Desk
- Navigate to "One Donor Agency" to view the donor database
- Use the search and filter options to find specific agencies

### 2. Create Your First Correspondence
1. Go to "One Donor Agency Correspondence"
2. Click "New"
3. Select a donor agency
4. Choose correspondence type (e.g., "Initial Contact")
5. Fill in the subject and content
6. Set follow-up date if needed
7. Save and send

### 3. Create Your First Proposal
1. Go to "One Donor Agency Proposal"
2. Click "New"
3. Select a donor agency
4. Enter proposal details
5. Add budget breakdown
6. Assign team members
7. Submit proposal

### 4. Use Workflow Automation
1. Go to "One Donor Agency Workflow"
2. Use automated functions:
   - Create initial contact workflow
   - Set up follow-up automation
   - Generate proposal workflows

## Core Features

### Donor Agency Management
- **Comprehensive Database**: 20+ pre-loaded international donor agencies
- **Smart Filtering**: Filter by funding focus, priority, status
- **Contact Management**: Complete contact information and history
- **Follow-up Tracking**: Automated reminders and task creation
- **Priority Management**: High/Medium/Low priority levels

### Communication Tracking
- **Complete History**: All communications in one place
- **Email Integration**: Send emails directly from system
- **Status Tracking**: Sent, Delivered, Read, Replied status
- **Outcome Tracking**: Positive/Negative response monitoring
- **Document Attachments**: Attach relevant files

### Proposal Management
- **Template System**: Pre-built proposal templates
- **Budget Management**: Detailed financial breakdown
- **Team Assignment**: Assign roles and responsibilities
- **Deadline Tracking**: Monitor submission and decision dates
- **Success Tracking**: Monitor approval rates and outcomes

### Workflow Automation
- **Automated Follow-ups**: System creates tasks for overdue items
- **Email Templates**: Standardized communication templates
- **Task Management**: Automatic task creation and assignment
- **Dashboard Monitoring**: Overview of all activities
- **Reporting**: Analytics and success metrics

## Workflow Management

### Initial Contact Process
1. **Identify Target Agency**
   - Review donor agency database
   - Check funding focus alignment
   - Verify contact information

2. **Create Initial Contact**
   - Use workflow automation
   - Customize email template
   - Set follow-up date (7 days)

3. **Track Response**
   - Monitor email status
   - Update correspondence record
   - Schedule next action

### Follow-up Management
1. **Automated Reminders**
   - System creates tasks for overdue follow-ups
   - Email notifications for upcoming deadlines
   - Dashboard alerts for urgent items

2. **Follow-up Actions**
   - Send follow-up emails
   - Schedule phone calls
   - Arrange meetings
   - Update agency status

### Proposal Management
1. **Proposal Creation**
   - Use templates for common proposals
   - Complete project details
   - Prepare budget breakdown
   - Assign team members

2. **Submission Process**
   - Review proposal completeness
   - Submit to donor agency
   - Create correspondence record
   - Set follow-up schedule

3. **Tracking and Follow-up**
   - Monitor proposal status
   - Follow up on decisions
   - Update outcomes
   - Learn from results

## API Documentation

### Donor Agency Functions

#### Get Donor Agencies by Focus
```python
@frappe.whitelist()
def get_donor_agencies_by_focus(focus_area):
    """Get donor agencies by funding focus area"""
    agencies = frappe.get_all(
        "One Donor Agency",
        filters={
            "funding_focus": ["like", f"%{focus_area}%"],
            "status": "Active"
        },
        fields=["name", "agency_name", "agency_type", "funding_range", "contact_person", "email"]
    )
    return agencies
```

#### Get High Priority Agencies
```python
@frappe.whitelist()
def get_high_priority_agencies():
    """Get high priority donor agencies"""
    agencies = frappe.get_all(
        "One Donor Agency",
        filters={
            "priority": "High",
            "status": "Active"
        },
        fields=["name", "agency_name", "agency_type", "contact_person", "email", "next_follow_up"]
    )
    return agencies
```

### Correspondence Functions

#### Create Initial Contact
```python
@frappe.whitelist()
def create_initial_contact(donor_agency, subject, content, contact_person=None, email=None):
    """Create initial contact correspondence"""
    correspondence = frappe.new_doc("One Donor Agency Correspondence")
    correspondence.donor_agency = donor_agency
    correspondence.correspondence_type = "Initial Contact"
    correspondence.subject = subject
    correspondence.content = content
    correspondence.communication_method = "Email"
    correspondence.direction = "Outgoing"
    correspondence.requires_follow_up = 1
    correspondence.follow_up_date = add_days(today(), 7)
    correspondence.insert()
    return correspondence.name
```

#### Get Email Templates
```python
@frappe.whitelist()
def get_email_templates():
    """Get available email templates"""
    templates = [
        {
            "name": "Initial Contact",
            "subject": "Introduction - One School Initiative Partnership Opportunity",
            "content": "Dear {contact_person}, ..."
        },
        # ... more templates
    ]
    return templates
```

### Proposal Functions

#### Create Proposal from Template
```python
@frappe.whitelist()
def create_proposal_from_template(template_name, donor_agency, project_name):
    """Create a new proposal from a template"""
    templates = {
        "education_infrastructure": {
            "proposal_type": "Project Proposal",
            "project_description": "Development of school infrastructure...",
            "project_duration": 12,
            "target_beneficiaries": 500
        }
        # ... more templates
    }
    # Implementation...
```

#### Get Proposal Dashboard
```python
@frappe.whitelist()
def get_proposal_dashboard():
    """Get proposal dashboard data"""
    dashboard = {
        "total_proposals": 0,
        "by_status": {},
        "by_priority": {},
        "upcoming_deadlines": [],
        "recent_activity": []
    }
    # Implementation...
    return dashboard
```

### Workflow Functions

#### Create Initial Contact Workflow
```python
@frappe.whitelist()
def create_initial_contact_workflow(donor_agency):
    """Create initial contact workflow for a donor agency"""
    # Creates correspondence, sets follow-up, creates tasks
    # Returns correspondence name
```

#### Get Workflow Dashboard
```python
@frappe.whitelist()
def get_workflow_dashboard():
    """Get workflow dashboard data"""
    dashboard = {
        "total_agencies": 0,
        "active_correspondences": 0,
        "pending_follow_ups": 0,
        "active_proposals": 0,
        "upcoming_deadlines": [],
        "recent_activities": []
    }
    # Implementation...
    return dashboard
```

## Troubleshooting

### Common Issues

#### 1. Follow-ups Not Created
**Problem**: Follow-up tasks are not being created automatically
**Solution**:
- Check if correspondence has "Requires Follow-up" checked
- Verify follow-up date is set
- Ensure user has proper permissions
- Check system logs for errors

#### 2. Emails Not Sending
**Problem**: Emails are not being sent from the system
**Solution**:
- Check SMTP configuration in Frappe settings
- Verify email addresses are valid
- Check system logs for email errors
- Test email functionality

#### 3. Tasks Not Assigned
**Problem**: Tasks are not being assigned to team members
**Solution**:
- Verify user assignments in correspondence records
- Check task permissions for users
- Review workflow settings
- Ensure users exist in the system

#### 4. Data Import Issues
**Problem**: Sample data is not importing correctly
**Solution**:
- Check CSV file format and encoding
- Verify all required fields are present
- Check for duplicate entries
- Review import script logs

### System Logs
Check system logs for detailed error information:
```bash
bench --site oneschool.org.ng logs
```

### Database Issues
If you encounter database-related issues:
```bash
bench --site oneschool.org.ng migrate
bench --site oneschool.org.ng clear-cache
```

## Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Code Standards
- Follow Python PEP 8 guidelines
- Use meaningful variable names
- Add comprehensive docstrings
- Include error handling
- Write unit tests for new features

### Documentation
- Update README for new features
- Add API documentation
- Include usage examples
- Document configuration options

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For technical support:
- Check the troubleshooting section
- Review Frappe documentation
- Contact system administrator
- Create an issue in the repository

## Changelog

### Version 1.0.0 (2024-12-19)
- Initial release
- Donor agency management
- Correspondence tracking
- Proposal management
- Workflow automation
- Email templates
- Dashboard analytics

## Acknowledgments

- Frappe Framework for the robust foundation
- One School Initiative team for requirements
- Open source community for inspiration
- All contributors and testers

---

**One School Initiative - Donor Agency Management System**
*Empowering education through effective donor relationships*
