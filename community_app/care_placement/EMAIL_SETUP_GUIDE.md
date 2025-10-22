# Email Setup Guide for CareDecision Pro

## Overview

The anonymous assessment export functionality includes email capabilities to send assessment reports to users. This guide explains how to configure email settings.

## Email Configuration

### 1. Frappe Email Settings

The system uses Frappe's built-in email functionality. Configure email settings in your `site_config.json` file:

```json
{
    "mail_server": "smtp.gmail.com",
    "mail_port": 587,
    "mail_login": "your-email@gmail.com",
    "mail_password": "your-app-password",
    "use_ssl": 1,
    "use_tls": 1
}
```

### 2. Gmail Setup (Recommended)

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password**:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate a new app password for "Mail"
3. **Use the app password** in your configuration (not your regular password)

### 3. Alternative Email Providers

#### Outlook/Hotmail
```json
{
    "mail_server": "smtp-mail.outlook.com",
    "mail_port": 587,
    "mail_login": "your-email@outlook.com",
    "mail_password": "your-password",
    "use_ssl": 0,
    "use_tls": 1
}
```

#### Yahoo
```json
{
    "mail_server": "smtp.mail.yahoo.com",
    "mail_port": 587,
    "mail_login": "your-email@yahoo.com",
    "mail_password": "your-app-password",
    "use_ssl": 0,
    "use_tls": 1
}
```

#### Custom SMTP Server
```json
{
    "mail_server": "your-smtp-server.com",
    "mail_port": 587,
    "mail_login": "your-username",
    "mail_password": "your-password",
    "use_ssl": 0,
    "use_tls": 1
}
```

## Testing Email Configuration

### 1. Test via Frappe Bench

```bash
# Test email configuration
bench --site your-site.com console

# In the console:
import frappe
frappe.sendmail(
    recipients=['test@example.com'],
    subject='Test Email',
    message='This is a test email from CareDecision Pro'
)
```

### 2. Test via API

Use the export functionality with email option to test if emails are being sent correctly.

## Troubleshooting

### Common Issues

1. **"Email service not configured"**
   - Check your `site_config.json` file
   - Verify email credentials
   - Test with a simple email first

2. **Authentication failed**
   - For Gmail: Use app password, not regular password
   - Enable "Less secure app access" (not recommended)
   - Check if 2FA is properly configured

3. **Connection timeout**
   - Check firewall settings
   - Verify SMTP server and port
   - Try different ports (587, 465, 25)

4. **SSL/TLS errors**
   - Try `"use_ssl": 0` and `"use_tls": 1`
   - Or `"use_ssl": 1` and `"use_tls": 0`
   - Check server SSL certificate

### Debug Mode

Enable debug logging to see detailed email errors:

```python
# In your site's hooks.py or custom app
import frappe
frappe.logger().setLevel('DEBUG')
```

## Security Considerations

1. **Use App Passwords** instead of regular passwords
2. **Store credentials securely** in `site_config.json`
3. **Limit email permissions** to sending only
4. **Monitor email usage** for abuse
5. **Use environment variables** for production

## Production Setup

For production environments:

1. **Use dedicated email service** (SendGrid, Mailgun, etc.)
2. **Set up SPF/DKIM records** for better deliverability
3. **Monitor bounce rates** and spam complaints
4. **Implement rate limiting** to prevent abuse
5. **Use environment variables** for sensitive data

## Fallback Behavior

If email is not configured:

- ✅ **PDF export still works**
- ✅ **User gets helpful error message**
- ✅ **System continues to function**
- ❌ **Email export is disabled**

## Support

If you need help configuring email:

1. Check the Frappe documentation
2. Test with a simple email first
3. Verify your email provider's SMTP settings
4. Contact system administrator

## Example Configuration Files

### Development (Gmail)
```json
{
    "mail_server": "smtp.gmail.com",
    "mail_port": 587,
    "mail_login": "dev@yourcompany.com",
    "mail_password": "your-app-password",
    "use_ssl": 0,
    "use_tls": 1
}
```

### Production (SendGrid)
```json
{
    "mail_server": "smtp.sendgrid.net",
    "mail_port": 587,
    "mail_login": "apikey",
    "mail_password": "your-sendgrid-api-key",
    "use_ssl": 0,
    "use_tls": 1
}
``` 