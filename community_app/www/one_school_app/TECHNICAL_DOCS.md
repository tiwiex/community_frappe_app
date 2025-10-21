# Technical Documentation - Donor Agency Management System

## Architecture Overview

The Donor Agency Management System is built on Frappe Framework and follows a modular architecture with clear separation of concerns. The system consists of multiple DocTypes that work together to provide comprehensive donor relationship management.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frappe Framework                         │
├─────────────────────────────────────────────────────────────┤
│  One School Initiative App                                  │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │ Donor Agency    │  │ Correspondence  │  │ Proposal     │ │
│  │ Management      │  │ Management      │  │ Management   │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │ Workflow        │  │ Email           │  │ Task         │ │
│  │ Automation      │  │ Integration     │  │ Management   │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## DocType Specifications

### 1. One Donor Agency

**Purpose**: Central repository for donor agencies and funding organizations

**Key Fields**:
```json
{
  "agency_name": "Data (Unique, Required)",
  "agency_type": "Select (Government, International NGO, Foundation, Corporate, etc.)",
  "contact_person": "Data",
  "email": "Data (Email validation)",
  "phone": "Data (Auto-formatted)",
  "website": "Data (URL validation)",
  "funding_focus": "Multi Select (Education, Infrastructure, Teacher Training, etc.)",
  "funding_range": "Select (Under ₦100,000 to Above ₦10,000,000)",
  "currency": "Select (NGN, USD, EUR, GBP, Multiple)",
  "status": "Select (Active, Inactive, Under Review, Suspended)",
  "priority": "Select (High, Medium, Low)",
  "last_contact_date": "Date",
  "next_follow_up": "Date"
}
```

**Validation Rules**:
- Email format validation
- Phone number formatting
- Website URL validation
- Unique agency names

**Methods**:
- `validate_email()`: Email format validation
- `validate_phone()`: Phone number validation
- `format_phone_number()`: Consistent phone formatting
- `mark_contact_made()`: Update last contact date
- `schedule_follow_up()`: Set next follow-up date

### 2. One Donor Agency Correspondence

**Purpose**: Track all communications with donor agencies

**Key Fields**:
```json
{
  "donor_agency": "Link to One Donor Agency (Required)",
  "correspondence_type": "Select (Initial Contact, Follow-up, Proposal Submission, etc.)",
  "subject": "Data (Required)",
  "communication_method": "Select (Email, Phone Call, In-Person Meeting, etc.)",
  "direction": "Select (Outgoing, Incoming)",
  "content": "Text Editor (Required)",
  "requires_follow_up": "Check",
  "follow_up_date": "Date",
  "assigned_to": "Link to User",
  "status": "Select (Draft, Sent, Delivered, Read, Replied, Closed)",
  "priority": "Select (Low, Medium, High, Urgent)",
  "outcome": "Select (Positive Response, Negative Response, No Response, etc.)"
}
```

**Validation Rules**:
- Email format validation
- Follow-up date validation
- Required field validation

**Methods**:
- `send_email()`: Send email correspondence
- `mark_as_replied()`: Mark as replied
- `schedule_follow_up()`: Schedule follow-up
- `close_correspondence()`: Close correspondence

### 3. One Donor Agency Proposal

**Purpose**: Manage funding proposals and applications

**Key Fields**:
```json
{
  "proposal_title": "Data (Unique, Required)",
  "donor_agency": "Link to One Donor Agency (Required)",
  "proposal_type": "Select (Grant Application, Partnership Proposal, etc.)",
  "project_name": "Data (Required)",
  "project_description": "Text Editor (Required)",
  "project_duration": "Int (Required)",
  "target_beneficiaries": "Int (Required)",
  "requested_amount": "Currency (Required)",
  "currency": "Select (NGN, USD, EUR, GBP)",
  "submission_date": "Date (Required)",
  "deadline": "Date (Required)",
  "status": "Select (Draft, Submitted, Under Review, Approved, Rejected)",
  "priority": "Select (Low, Medium, High, Critical)",
  "success_probability": "Select (Very Low to Very High)"
}
```

**Validation Rules**:
- Date validation (deadline cannot be in past)
- Budget validation (amount must be positive)
- Project duration calculation

**Methods**:
- `submit_proposal()`: Submit proposal
- `update_outcome()`: Update proposal outcome
- `create_follow_up_task()`: Create follow-up task

## Child Tables

### 1. One Donor Agency Correspondence Attachment
```json
{
  "attachment_name": "Data (Required)",
  "attachment_type": "Select (Document, Image, Spreadsheet, etc.)",
  "file": "Attach (Required)",
  "description": "Small Text"
}
```

### 2. One Donor Agency Proposal Budget
```json
{
  "budget_item": "Data (Required)",
  "description": "Small Text",
  "amount": "Currency (Required)",
  "category": "Select (Personnel, Equipment, Materials, etc.)",
  "notes": "Small Text"
}
```

### 3. One Donor Agency Proposal Team
```json
{
  "team_member": "Link to User (Required)",
  "role": "Data (Required)",
  "responsibilities": "Small Text",
  "time_commitment": "Int (Default: 100)"
}
```

## API Endpoints

### Donor Agency APIs

#### Get Agencies by Focus
```python
@frappe.whitelist()
def get_donor_agencies_by_focus(focus_area):
    """Get donor agencies by funding focus area"""
    return frappe.get_all(
        "One Donor Agency",
        filters={
            "funding_focus": ["like", f"%{focus_area}%"],
            "status": "Active"
        },
        fields=["name", "agency_name", "agency_type", "funding_range", "contact_person", "email"]
    )
```

#### Get High Priority Agencies
```python
@frappe.whitelist()
def get_high_priority_agencies():
    """Get high priority donor agencies"""
    return frappe.get_all(
        "One Donor Agency",
        filters={"priority": "High", "status": "Active"},
        fields=["name", "agency_name", "agency_type", "contact_person", "email", "next_follow_up"]
    )
```

#### Get Agencies Due for Follow-up
```python
@frappe.whitelist()
def get_agencies_due_for_follow_up():
    """Get agencies that are due for follow-up"""
    return frappe.get_all(
        "One Donor Agency",
        filters={
            "next_follow_up": ["<=", frappe.utils.today()],
            "status": "Active"
        },
        fields=["name", "agency_name", "contact_person", "email", "next_follow_up"]
    )
```

### Correspondence APIs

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

#### Get Correspondence Summary
```python
@frappe.whitelist()
def get_correspondence_summary(donor_agency):
    """Get correspondence summary for a donor agency"""
    correspondences = frappe.get_all(
        "One Donor Agency Correspondence",
        filters={"donor_agency": donor_agency},
        fields=["name", "subject", "correspondence_type", "status", "created", "outcome"]
    )
    
    summary = {
        "total": len(correspondences),
        "by_type": {},
        "by_status": {},
        "recent": correspondences[:5]
    }
    
    for corr in correspondences:
        corr_type = corr.correspondence_type
        status = corr.status
        summary["by_type"][corr_type] = summary["by_type"].get(corr_type, 0) + 1
        summary["by_status"][status] = summary["by_status"].get(status, 0) + 1
    
    return summary
```

#### Get Due Follow-ups
```python
@frappe.whitelist()
def get_due_follow_ups():
    """Get correspondences due for follow-up"""
    return frappe.get_all(
        "One Donor Agency Correspondence",
        filters={
            "requires_follow_up": 1,
            "follow_up_date": ["<=", frappe.utils.today()],
            "status": ["!=", "Closed"]
        },
        fields=["name", "donor_agency", "subject", "follow_up_date", "assigned_to"]
    )
```

### Proposal APIs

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
    
    proposals = frappe.get_all(
        "One Donor Agency Proposal",
        fields=["name", "proposal_title", "donor_agency", "status", "priority", "deadline", "requested_amount", "currency"]
    )
    
    dashboard["total_proposals"] = len(proposals)
    
    for proposal in proposals:
        status = proposal.status
        priority = proposal.priority
        dashboard["by_status"][status] = dashboard["by_status"].get(status, 0) + 1
        dashboard["by_priority"][priority] = dashboard["by_priority"].get(priority, 0) + 1
        
        if proposal.deadline:
            days_to_deadline = (proposal.deadline - today()).days
            if 0 <= days_to_deadline <= 30:
                dashboard["upcoming_deadlines"].append({
                    "name": proposal.name,
                    "title": proposal.proposal_title,
                    "donor_agency": proposal.donor_agency,
                    "deadline": proposal.deadline,
                    "days_remaining": days_to_deadline
                })
    
    dashboard["upcoming_deadlines"].sort(key=lambda x: x["days_remaining"])
    return dashboard
```

#### Create Proposal from Template
```python
@frappe.whitelist()
def create_proposal_from_template(template_name, donor_agency, project_name):
    """Create a new proposal from a template"""
    templates = {
        "education_infrastructure": {
            "proposal_type": "Project Proposal",
            "project_description": "Development of school infrastructure including classrooms, libraries, and laboratories",
            "project_duration": 12,
            "target_beneficiaries": 500
        },
        "teacher_training": {
            "proposal_type": "Capacity Building",
            "project_description": "Comprehensive teacher training program to improve teaching quality",
            "project_duration": 6,
            "target_beneficiaries": 100
        },
        "student_support": {
            "proposal_type": "Project Proposal",
            "project_description": "Student support program including scholarships and learning materials",
            "project_duration": 24,
            "target_beneficiaries": 200
        }
    }
    
    if template_name not in templates:
        frappe.throw(f"Template '{template_name}' not found")
    
    template = templates[template_name]
    
    proposal = frappe.new_doc("One Donor Agency Proposal")
    proposal.donor_agency = donor_agency
    proposal.proposal_title = f"{project_name} - {template['proposal_type']}"
    proposal.proposal_type = template["proposal_type"]
    proposal.project_name = project_name
    proposal.project_description = template["project_description"]
    proposal.project_duration = template["project_duration"]
    proposal.target_beneficiaries = template["target_beneficiaries"]
    proposal.status = "Draft"
    proposal.priority = "Medium"
    proposal.insert()
    
    return proposal.name
```

### Workflow APIs

#### Create Initial Contact Workflow
```python
@frappe.whitelist()
def create_initial_contact_workflow(donor_agency):
    """Create initial contact workflow for a donor agency"""
    try:
        agency = frappe.get_doc("One Donor Agency", donor_agency)
        
        correspondence = frappe.new_doc("One Donor Agency Correspondence")
        correspondence.donor_agency = donor_agency
        correspondence.correspondence_type = "Initial Contact"
        correspondence.subject = f"Introduction - One School Initiative Partnership Opportunity"
        correspondence.content = f"""Dear {agency.contact_person or 'Team'},

I hope this email finds you well. I am writing to introduce the One School Initiative, a non-profit organization dedicated to improving education in Nigeria through school infrastructure development, teacher training, and student support programs.

We are reaching out to explore potential partnership opportunities with {agency.agency_name}. Your organization's commitment to {', '.join(agency.funding_focus or [])} aligns perfectly with our mission to transform education in underserved communities.

We would be grateful for the opportunity to discuss how we might work together to create lasting impact in Nigerian schools.

Thank you for your time and consideration.

Best regards,
One School Initiative Team"""
        correspondence.communication_method = "Email"
        correspondence.direction = "Outgoing"
        correspondence.contact_person = agency.contact_person
        correspondence.email = agency.email
        correspondence.phone = agency.phone
        correspondence.requires_follow_up = 1
        correspondence.follow_up_date = add_days(today(), 7)
        correspondence.status = "Draft"
        correspondence.priority = "High" if agency.priority == "High" else "Medium"
        correspondence.insert()
        
        create_follow_up_task(correspondence.name, "Initial Contact Follow-up", 7)
        return correspondence.name
        
    except Exception as e:
        frappe.throw(f"Error creating initial contact workflow: {str(e)}")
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
    
    dashboard["total_agencies"] = frappe.db.count("One Donor Agency", {"status": "Active"})
    dashboard["active_correspondences"] = frappe.db.count(
        "One Donor Agency Correspondence",
        {"status": ["in", ["Draft", "Sent", "Delivered", "Read"]]}
    )
    dashboard["pending_follow_ups"] = frappe.db.count(
        "One Donor Agency Correspondence",
        {
            "requires_follow_up": 1,
            "follow_up_date": ["<=", today()],
            "status": ["!=", "Closed"]
        }
    )
    dashboard["active_proposals"] = frappe.db.count(
        "One Donor Agency Proposal",
        {"status": ["in", ["Draft", "Submitted", "Under Review"]]}
    )
    
    return dashboard
```

## Database Schema

### One Donor Agency Table
```sql
CREATE TABLE `tabOne Donor Agency` (
  `name` varchar(140) NOT NULL,
  `agency_name` varchar(140) NOT NULL,
  `agency_type` varchar(140) NOT NULL,
  `contact_person` varchar(140),
  `designation` varchar(140),
  `phone` varchar(140),
  `email` varchar(140),
  `website` varchar(140),
  `address` text,
  `city` varchar(140),
  `state` varchar(140),
  `country` varchar(140),
  `funding_focus` text,
  `funding_range` varchar(140),
  `currency` varchar(140),
  `application_process` longtext,
  `requirements` longtext,
  `deadlines` varchar(140),
  `description` longtext,
  `partnership_history` longtext,
  `success_stories` longtext,
  `notes` longtext,
  `status` varchar(140) NOT NULL,
  `priority` varchar(140),
  `last_contact_date` date,
  `next_follow_up` date,
  `is_featured` int(1) DEFAULT 0,
  PRIMARY KEY (`name`),
  UNIQUE KEY `agency_name` (`agency_name`)
);
```

### One Donor Agency Correspondence Table
```sql
CREATE TABLE `tabOne Donor Agency Correspondence` (
  `name` varchar(140) NOT NULL,
  `donor_agency` varchar(140) NOT NULL,
  `correspondence_type` varchar(140) NOT NULL,
  `subject` varchar(140) NOT NULL,
  `contact_person` varchar(140),
  `email` varchar(140),
  `phone` varchar(140),
  `communication_method` varchar(140) NOT NULL,
  `direction` varchar(140) NOT NULL,
  `content` longtext NOT NULL,
  `requires_follow_up` int(1) DEFAULT 0,
  `follow_up_date` date,
  `follow_up_notes` text,
  `assigned_to` varchar(140),
  `status` varchar(140) NOT NULL,
  `priority` varchar(140),
  `outcome` varchar(140),
  `next_action` text,
  `related_proposal` varchar(140),
  `meeting_notes` longtext,
  `internal_notes` longtext,
  `tags` text,
  PRIMARY KEY (`name`),
  KEY `donor_agency` (`donor_agency`)
);
```

## Security Considerations

### Access Control
- All DocTypes have proper permissions
- System Manager has full access
- Other roles can be configured as needed
- Sensitive data is protected

### Data Validation
- Email format validation
- Phone number formatting
- URL validation
- Required field validation
- Date validation

### Error Handling
- Comprehensive try-catch blocks
- Detailed error logging
- User-friendly error messages
- Graceful degradation

## Performance Optimization

### Database Indexes
- Primary keys on all tables
- Foreign key indexes
- Search field indexes
- Status field indexes

### Query Optimization
- Efficient filtering
- Limited field selection
- Proper joins
- Caching where appropriate

### Memory Management
- Proper cleanup of temporary objects
- Efficient data structures
- Minimal memory footprint

## Testing

### Unit Tests
- Test all validation methods
- Test API endpoints
- Test workflow functions
- Test error handling

### Integration Tests
- Test complete workflows
- Test data import/export
- Test email functionality
- Test task creation

### Performance Tests
- Test with large datasets
- Test concurrent users
- Test memory usage
- Test response times

## Deployment

### Production Setup
1. Configure SMTP settings
2. Set up email templates
3. Configure user permissions
4. Import sample data
5. Test all functionality

### Monitoring
- System logs
- Error tracking
- Performance metrics
- User activity

### Backup
- Regular database backups
- File system backups
- Configuration backups
- Disaster recovery plan

## Maintenance

### Regular Tasks
- Database optimization
- Log cleanup
- Cache clearing
- Security updates

### Monitoring
- System health checks
- Performance monitoring
- Error tracking
- User feedback

### Updates
- Version control
- Change management
- Testing procedures
- Rollback plans

---

This technical documentation provides comprehensive information about the Donor Agency Management System's architecture, implementation, and maintenance. For additional support, refer to the main README.md file or contact the development team.
