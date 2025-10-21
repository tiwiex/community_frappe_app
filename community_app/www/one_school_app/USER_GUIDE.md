# User Guide - Donor Agency Management System

## Welcome to the Donor Agency Management System

This guide will help you effectively use the Donor Agency Management System for the One School Initiative. The system is designed to help you manage relationships with donor agencies, track communications, and manage funding proposals.

## Getting Started

### 1. Accessing the System
- Login to your Frappe Desk
- Navigate to the "One School App" module
- You'll see the main menu with all available DocTypes

### 2. Understanding the Interface
The system is organized into several main sections:
- **Donor Agencies**: Manage your donor database
- **Correspondence**: Track all communications
- **Proposals**: Manage funding applications
- **Workflow**: Automated processes and templates

## Managing Donor Agencies

### Viewing the Donor Database
1. Go to **One Donor Agency** from the main menu
2. You'll see a list of all donor agencies
3. Use the search bar to find specific agencies
4. Use filters to narrow down results by:
   - Agency type
   - Priority level
   - Status
   - Funding focus

### Adding a New Donor Agency
1. Click **New** to create a new donor agency
2. Fill in the required fields:
   - **Agency Name**: Official name of the organization
   - **Agency Type**: Select from dropdown (Government, International NGO, Foundation, etc.)
   - **Contact Person**: Primary contact at the agency
   - **Email**: Contact email address
   - **Phone**: Contact phone number
3. Complete additional information:
   - **Address**: Complete address details
   - **Funding Focus**: Select areas of interest
   - **Funding Range**: Typical funding amounts
   - **Priority**: Set priority level (High, Medium, Low)
4. Click **Save** to create the agency

### Editing Donor Agency Information
1. Open the donor agency record
2. Click **Edit** to modify information
3. Update the necessary fields
4. Click **Save** to save changes

### Setting Follow-up Dates
1. Open the donor agency record
2. Set the **Next Follow-up** date
3. The system will create reminders for this date
4. Use the **Mark Contact Made** button to update last contact date

## Managing Communications

### Creating New Correspondence
1. Go to **One Donor Agency Correspondence**
2. Click **New** to create a new correspondence
3. Fill in the details:
   - **Donor Agency**: Select from dropdown
   - **Correspondence Type**: Choose type (Initial Contact, Follow-up, etc.)
   - **Subject**: Brief description of the communication
   - **Content**: Detailed message content
   - **Communication Method**: How you're contacting them
   - **Direction**: Outgoing or Incoming
4. Set follow-up requirements if needed
5. Click **Save** to create the correspondence

### Sending Emails
1. Create a correspondence record
2. Fill in the email content
3. Click **Send Email** button
4. The system will send the email and update the status
5. Track the email status (Sent, Delivered, Read, Replied)

### Managing Follow-ups
1. Set **Requires Follow-up** to Yes
2. Set the **Follow-up Date**
3. Assign to a team member
4. The system will create a task for follow-up
5. Use the **Schedule Follow-up** button for quick setup

### Tracking Outcomes
1. Update the **Outcome** field after receiving a response
2. Add **Next Action** notes
3. Use **Internal Notes** for team communication
4. Close correspondence when complete

## Managing Proposals

### Creating a New Proposal
1. Go to **One Donor Agency Proposal**
2. Click **New** to create a new proposal
3. Fill in the basic information:
   - **Proposal Title**: Descriptive title
   - **Donor Agency**: Select from dropdown
   - **Proposal Type**: Choose type (Grant Application, Partnership Proposal, etc.)
   - **Project Name**: Name of the project
   - **Project Description**: Detailed description
4. Set funding information:
   - **Requested Amount**: Amount you're requesting
   - **Currency**: Currency for the amount
   - **Budget Breakdown**: Add detailed budget items
5. Set timeline:
   - **Submission Date**: When you're submitting
   - **Deadline**: Application deadline
   - **Project Start/End Dates**: Project timeline
6. Assign team members
7. Upload supporting documents
8. Click **Save** to create the proposal

### Using Proposal Templates
1. Click **Create from Template** button
2. Select a template:
   - **Education Infrastructure**: For school building projects
   - **Teacher Training**: For capacity building projects
   - **Student Support**: For scholarship and support programs
3. Enter project name and select donor agency
4. The system will create a proposal with pre-filled information
5. Customize the details as needed

### Submitting Proposals
1. Complete all required information
2. Review the proposal thoroughly
3. Click **Submit Proposal** button
4. The system will:
   - Update the status to "Submitted"
   - Create a correspondence record
   - Set up follow-up tasks
   - Send notification emails

### Tracking Proposal Status
1. Monitor the **Status** field:
   - **Draft**: Still being prepared
   - **Submitted**: Sent to donor agency
   - **Under Review**: Being reviewed by donor
   - **Approved**: Proposal accepted
   - **Rejected**: Proposal declined
2. Update the **Outcome** when you receive a decision
3. Add **Outcome Notes** with details
4. Use **Lessons Learned** to record insights

## Using Workflow Automation

### Initial Contact Workflow
1. Go to **One Donor Agency Workflow**
2. Click **Create Initial Contact Workflow**
3. Select a donor agency
4. The system will:
   - Create a standardized initial contact email
   - Set up follow-up reminders
   - Create tasks for team members
   - Track the communication

### Follow-up Automation
1. Use **Create Follow-up Workflow** for ongoing communications
2. The system will:
   - Create follow-up emails
   - Set appropriate follow-up dates
   - Create tasks for team members
   - Track response status

### Proposal Workflow
1. Use **Create Proposal Workflow** for funding applications
2. The system will:
   - Create proposal records
   - Set up correspondence
   - Create follow-up tasks
   - Track proposal status

## Dashboard and Reporting

### Main Dashboard
1. Go to **One Donor Agency Workflow**
2. Click **Get Workflow Dashboard** to see:
   - Total number of agencies
   - Active correspondences
   - Pending follow-ups
   - Active proposals
   - Upcoming deadlines
   - Recent activities

### Agency Communication Summary
1. Select a donor agency
2. Click **Get Communication Summary** to see:
   - Total correspondences
   - Correspondence by type
   - Correspondence by status
   - Recent activities
   - Proposal history

### Proposal Dashboard
1. Go to **One Donor Agency Proposal**
2. Click **Get Proposal Dashboard** to see:
   - Total proposals
   - Proposals by status
   - Proposals by priority
   - Upcoming deadlines
   - Recent activity

## Best Practices

### Communication Management
- **Always link correspondence to donor agencies**
- **Set appropriate follow-up dates**
- **Use standardized email templates**
- **Track all communication methods**
- **Update status promptly**

### Proposal Management
- **Use templates for consistency**
- **Set realistic deadlines**
- **Assign clear responsibilities**
- **Track all supporting documents**
- **Follow up regularly**

### Task Management
- **Create tasks for all follow-ups**
- **Set appropriate priorities**
- **Assign to specific team members**
- **Use clear descriptions**
- **Update task status**

### Data Management
- **Keep contact information current**
- **Update agency status regularly**
- **Record all interactions**
- **Track outcomes and learnings**
- **Maintain data quality**

## Troubleshooting

### Common Issues

#### 1. Can't Find a Donor Agency
**Solution**:
- Check if the agency exists in the database
- Use the search function
- Check filters
- Verify spelling of the agency name

#### 2. Follow-ups Not Created
**Solution**:
- Check if "Requires Follow-up" is checked
- Verify follow-up date is set
- Ensure you have proper permissions
- Contact system administrator

#### 3. Emails Not Sending
**Solution**:
- Check email configuration
- Verify recipient addresses
- Check system logs
- Contact technical support

#### 4. Tasks Not Assigned
**Solution**:
- Verify user assignments
- Check task permissions
- Review workflow settings
- Contact system administrator

### Getting Help

#### System Administrator
- For technical issues
- For permission problems
- For system configuration
- For data import/export

#### Team Lead
- For workflow questions
- For process improvements
- For training needs
- For best practices

#### Technical Support
- For system errors
- For performance issues
- For integration problems
- For security concerns

## Tips and Tricks

### Efficient Navigation
- Use the search function to quickly find records
- Use filters to narrow down results
- Bookmark frequently used pages
- Use keyboard shortcuts where available

### Data Entry
- Use templates for common entries
- Copy similar records to save time
- Use bulk operations for multiple records
- Validate data before saving

### Communication
- Use standardized templates
- Set up email signatures
- Track all communications
- Follow up promptly

### Reporting
- Use dashboards for quick overviews
- Export data for external analysis
- Set up regular reports
- Track key metrics

## Training Resources

### Online Documentation
- Main README.md file
- Technical documentation
- API documentation
- User guides

### Video Tutorials
- System overview
- Basic operations
- Advanced features
- Troubleshooting

### Best Practices Guide
- Communication management
- Proposal development
- Workflow optimization
- Team collaboration

## Support and Maintenance

### Regular Maintenance
- Update contact information
- Review and update follow-ups
- Clean up old records
- Backup important data

### System Updates
- Check for new features
- Review release notes
- Test new functionality
- Update documentation

### Performance Optimization
- Regular system maintenance
- Database optimization
- Cache management
- Log cleanup

## Conclusion

The Donor Agency Management System is a powerful tool for managing your relationships with donor agencies. By following the guidelines in this user guide, you can effectively:

- Manage your donor database
- Track all communications
- Manage funding proposals
- Automate follow-up processes
- Generate reports and analytics

Remember to:
- Use the system consistently
- Follow best practices
- Keep data current
- Communicate with your team
- Learn from outcomes

For additional support, refer to the technical documentation or contact your system administrator.

---

**Happy managing your donor relationships!**
