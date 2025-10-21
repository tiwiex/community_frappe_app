# Communication Management System

## Overview

The Communication Management System is a comprehensive web-based interface for managing donor agency communications, proposals, and workflows for the One School Initiative. It provides an intuitive, password-protected interface for tracking all interactions with donor agencies.

## Features

### 🔐 **Security**
- Password-protected access
- Session management with automatic timeout
- Account lockout after failed attempts
- Secure authentication system

### 📧 **Communication Management**
- Track all communications with donor agencies
- Categorize by type (Initial Contact, Follow-up, Proposal Submission, etc.)
- Multiple communication methods (Email, Phone, Meeting, etc.)
- Follow-up reminders and task creation
- Status tracking and outcome management

### 📋 **Proposal Management**
- Create and manage funding proposals
- Budget breakdown and financial tracking
- Team assignment and responsibility management
- Deadline monitoring and alerts
- Success rate tracking

### 🏢 **Donor Agency Management**
- Comprehensive agency database
- Contact information and relationship history
- Funding focus and preference tracking
- Priority levels and follow-up scheduling
- Connection dashboard with quick actions

### 🤖 **Workflow Automation**
- Initial contact workflow automation
- Follow-up reminder system
- Proposal submission workflows
- Task creation and assignment
- Email template management

### 📊 **Dashboard & Analytics**
- Real-time dashboard with key metrics
- Communication statistics and trends
- Proposal success rates
- Upcoming deadlines and overdue items
- Recent activity tracking

## Installation

### Prerequisites
- Frappe Framework installed
- One School Initiative app installed
- Web server (Apache/Nginx) configured
- SSL certificate (recommended for production)

### Setup Steps

1. **Navigate to the communication system directory**:
   ```bash
   cd /home/frappe/frappe-bench/apps/one_app/one_app/www/comms
   ```

2. **Set proper permissions**:
   ```bash
   chmod 755 /home/frappe/frappe-bench/apps/one_app/one_app/www/comms
   chmod 644 /home/frappe/frappe-bench/apps/one_app/one_app/www/comms/*
   ```

3. **Configure web server** (if using Apache):
   ```apache
   <VirtualHost *:80>
       ServerName comms.oneschool.org.ng
       DocumentRoot /home/frappe/frappe-bench/apps/one_app/one_app/www/comms
       
       <Directory /home/frappe/frappe-bench/apps/one_app/one_app/www/comms>
           AllowOverride All
           Require all granted
       </Directory>
   </VirtualHost>
   ```

4. **Update configuration**:
   - Edit `config.js` to set your desired password
   - Update API endpoints if needed
   - Configure email settings

## Usage

### Accessing the System

1. **Navigate to the communication system**:
   ```
   https://your-domain.com/comms/
   ```

2. **Login with password**:
   - Default password: `OneSchool2024!`
   - Change this in `config.js` for security

3. **Dashboard Overview**:
   - View key metrics and statistics
   - Access recent communications
   - See urgent actions and deadlines

### Creating Communications

1. **New Communication**:
   - Click "New Communication" button
   - Select donor agency from dropdown
   - Choose communication type and method
   - Enter subject and content
   - Set follow-up date if needed
   - Save and send

2. **Quick Actions**:
   - Use agency dashboard for quick actions
   - Create communications directly from agency view
   - Use workflow automation for common tasks

### Managing Proposals

1. **Create Proposal**:
   - Select donor agency
   - Enter proposal details
   - Set budget breakdown
   - Assign team members
   - Set deadlines and priorities

2. **Track Progress**:
   - Monitor proposal status
   - Update outcomes and decisions
   - Follow up on submissions
   - Learn from results

### Using Workflows

1. **Initial Contact Workflow**:
   - Select target agency
   - System creates standardized email
   - Sets up follow-up reminders
   - Creates tasks for team members

2. **Follow-up Workflow**:
   - Automated follow-up reminders
   - Task creation for overdue items
   - Priority-based assignments
   - Outcome tracking

## Configuration

### Authentication Settings

Edit `config.js` to customize authentication:

```javascript
auth: {
    password: 'YourSecurePassword', // Change this
    maxAttempts: 5,
    lockoutTime: 15 * 60 * 1000, // 15 minutes
    sessionTimeout: 8 * 60 * 60 * 1000, // 8 hours
}
```

### Email Templates

Customize email templates in `config.js`:

```javascript
email: {
    templates: {
        'Initial Contact': {
            subject: 'Your custom subject',
            content: 'Your custom email content...'
        }
    }
}
```

### API Configuration

Update API settings for Frappe integration:

```javascript
api: {
    baseUrl: '/api/method/',
    timeout: 30000,
    retryAttempts: 3
}
```

## Security

### Password Protection
- Strong password requirement
- Account lockout after failed attempts
- Session timeout for security
- Secure token storage

### Access Control
- Password-based authentication
- Session management
- Automatic logout on inactivity
- Secure communication protocols

### Data Protection
- Encrypted data transmission
- Secure file uploads
- Input validation and sanitization
- XSS and CSRF protection

## Troubleshooting

### Common Issues

#### 1. Cannot Access System
**Problem**: Getting authentication errors
**Solution**:
- Check password in `config.js`
- Clear browser cache and cookies
- Check session timeout settings

#### 2. API Calls Failing
**Problem**: Data not loading or saving
**Solution**:
- Check Frappe API endpoints
- Verify authentication tokens
- Check network connectivity
- Review browser console for errors

#### 3. Emails Not Sending
**Problem**: Email functionality not working
**Solution**:
- Check email configuration
- Verify SMTP settings in Frappe
- Test email functionality
- Check system logs

#### 4. Performance Issues
**Problem**: System running slowly
**Solution**:
- Check database performance
- Optimize queries
- Clear browser cache
- Check server resources

### Debug Mode

Enable debug mode in `config.js`:

```javascript
logging: {
    enabled: true,
    level: 'debug',
    logToConsole: true
}
```

## Customization

### Adding New Features

1. **New Communication Types**:
   - Add to `config.js` templates
   - Update form options
   - Create workflow automation

2. **Custom Fields**:
   - Modify form templates
   - Update validation rules
   - Add to database schema

3. **New Workflows**:
   - Create workflow functions
   - Add to automation system
   - Update UI components

### Styling Customization

Edit CSS in `index.html`:

```css
:root {
    --primary-color: #your-color;
    --secondary-color: #your-color;
    /* Add your custom colors */
}
```

### Adding New Pages

1. Create new HTML file
2. Add navigation links
3. Implement JavaScript functionality
4. Update routing system

## Maintenance

### Regular Tasks

1. **Update Passwords**:
   - Change default passwords
   - Rotate authentication tokens
   - Update security settings

2. **Monitor Logs**:
   - Check authentication logs
   - Monitor API usage
   - Review error logs

3. **Backup Data**:
   - Regular database backups
   - File system backups
   - Configuration backups

### Updates

1. **System Updates**:
   - Update Frappe framework
   - Update communication system
   - Test new features

2. **Security Updates**:
   - Apply security patches
   - Update dependencies
   - Review access controls

## Support

### Getting Help

1. **Documentation**:
   - Read this README file
   - Check Frappe documentation
   - Review system logs

2. **Technical Support**:
   - Contact system administrator
   - Check error logs
   - Review configuration

3. **Feature Requests**:
   - Submit enhancement requests
   - Suggest improvements
   - Report bugs

### Contact Information

- **System Administrator**: admin@oneschool.org.ng
- **Technical Support**: support@oneschool.org.ng
- **Documentation**: docs@oneschool.org.ng

## License

This communication management system is part of the One School Initiative project and is licensed under the MIT License.

## Changelog

### Version 1.0.0 (2024-12-19)
- Initial release
- Password-protected access
- Communication management
- Proposal tracking
- Workflow automation
- Dashboard analytics
- Agency management
- Security features

---

**One School Initiative - Communication Management System**
*Empowering education through effective donor relationships*

