# Anonymous Assessment Export Functionality

## Overview

This feature allows anonymous users to export their assessment results in two ways:
1. **PDF Download**: Generate and download a professional assessment report as a PDF
2. **Email Export**: Send the assessment report via email to specified email addresses

## Features

### 🔓 Anonymous Access
- No account creation required
- Session-based data handling
- Temporary storage with automatic cleanup
- Privacy-focused design

### 📄 PDF Export
- Professional assessment report format
- Includes all assessment scores and recommendations
- AI prediction results with confidence levels
- Clinical notes and next steps
- Branded with CareDecision Pro styling

### 📧 Email Export
- HTML email with assessment summary
- PDF attachment with full report
- Professional email template
- Support for multiple recipients
- Call-to-action for account creation

## Implementation Details

### API Endpoint

**URL**: `/api/method/care_placement.www.product.api.export_anonymous_assessment`

**Method**: POST

**Request Body**:
```json
{
    "assessment_data": {
        "patient_name": "John Doe",
        "age": 75,
        "gender": "Male",
        "mmse_score": 24,
        "moca_score": 22,
        "adl_score": 5,
        "iadl_score": 6,
        "mobility": "Walker",
        "fall_risk": "Medium",
        "gds_score": 8,
        "social_support": "Medium",
        "living_situation": "Alone",
        "primary_diagnosis": "Dementia",
        "comorbidities": 2,
        "predicted_care_type": "Assisted Living",
        "prediction_confidence": 87,
        "model_version": "v1.0"
    },
    "export_type": "pdf", // "pdf", "email", or "both"
    "email_address": "user@example.com", // required for email export
    "session_id": "anon_1234567890_abc123"
}
```

**Response**:
```json
{
    "success": true,
    "data": {
        "pdf_url": "/files/assessment_report_1234567890.pdf",
        "pdf_filename": "assessment_report_1234567890.pdf",
        "email_sent": true,
        "message": "Export completed successfully"
    }
}
```

### Frontend Integration

#### Family Assessment Page (`www/family-assessment.html`)
- Added "📧 Email Report" button in registration prompt
- Email input modal with validation
- Loading indicators during export
- Success/error feedback

#### Professional Assessment Page (`www/professional-assessment.html`)
- Added export section with PDF and Email buttons
- Support for multiple email recipients
- Professional styling consistent with clinical interface

### Key Functions

#### Backend Functions
- `export_anonymous_assessment()`: Main API endpoint
- `create_temp_assessment_doc()`: Creates temporary assessment object
- `send_assessment_email()`: Handles email sending with PDF attachment
- `generate_assessment_pdf_content()`: Generates PDF content (existing)
- `create_pdf_file()`: Creates PDF file (existing)

#### Frontend Functions
- `exportAssessment()`: Main export function for family assessment
- `showEmailExport()`: Shows email input modal
- `sendEmailReport()`: Validates and sends email
- `exportProfessionalAssessment()`: Main export function for professional assessment
- `showProfessionalEmailExport()`: Shows email modal for professionals

## Usage Examples

### PDF Export Only
```javascript
exportAssessment('pdf');
```

### Email Export Only
```javascript
exportAssessment('email', 'user@example.com');
```

### Both PDF and Email
```javascript
exportAssessment('both', 'user@example.com');
```

## Security & Privacy

### Data Protection
- No permanent storage of anonymous assessment data
- Session-based temporary storage
- Automatic cleanup after 30 days
- No personal information required

### Email Security
- Email validation on both frontend and backend
- Rate limiting (implemented via Frappe framework)
- Professional email templates
- No sensitive data in email body

## Testing

### Manual Testing
1. Complete an anonymous assessment
2. Click "📧 Email Report" button
3. Enter valid email address
4. Verify email received with PDF attachment
5. Test PDF download functionality

### Automated Testing
Run the test script:
```bash
python test_export_functionality.py
```

## Configuration

### Email Settings
Ensure Frappe email settings are configured in `site_config.json`:
```json
{
    "mail_server": "smtp.gmail.com",
    "mail_port": 587,
    "mail_login": "your-email@gmail.com",
    "mail_password": "your-app-password",
    "use_ssl": 1
}
```

### PDF Generation
Requires `pdfkit` library:
```bash
pip install pdfkit
```

## Error Handling

### Common Issues
1. **PDF Generation Failed**: Check if `pdfkit` is installed and `wkhtmltopdf` is available
2. **Email Not Sent**: Verify email server configuration
3. **Invalid Email**: Frontend validation prevents invalid emails
4. **Missing Data**: API validates required assessment data

### Error Responses
```json
{
    "success": false,
    "error": "Error description",
    "error_code": "ERROR_TYPE"
}
```

## Future Enhancements

### Planned Features
- [ ] Email templates customization
- [ ] Multiple language support
- [ ] Advanced PDF styling options
- [ ] Email scheduling
- [ ] Export history tracking
- [ ] Bulk export functionality

### Integration Opportunities
- [ ] Integration with existing user accounts
- [ ] Assessment history migration
- [ ] Referral program integration
- [ ] Legal document generation

## Support

For technical support or questions about this functionality, please refer to the main project documentation or contact the development team. 