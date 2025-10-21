# One Donor Agency DocType

This DocType manages donor agencies for the One School Initiative NGO, providing a comprehensive repository of potential funding partners.

## Features

### Core Information
- **Agency Name**: Official name of the donor agency
- **Agency Type**: Categorization (Government, International NGO, Foundation, Corporate, etc.)
- **Contact Information**: Person, designation, phone, email, website
- **Address**: Complete address information

### Funding Details
- **Funding Focus Areas**: Multi-select field for areas of interest
- **Funding Range**: Typical funding amounts
- **Currency**: Preferred currency for funding
- **Application Process**: How to apply for funding
- **Requirements**: Eligibility criteria
- **Deadlines**: Application deadlines

### Relationship Management
- **Partnership History**: Previous collaborations
- **Success Stories**: Notable achievements
- **Priority Level**: High, Medium, or Low priority
- **Follow-up Tracking**: Last contact and next follow-up dates

## Usage

### Creating a New Donor Agency
1. Navigate to "One Donor Agency" in the Frappe Desk
2. Click "New" to create a new record
3. Fill in the required fields (marked with *)
4. Save the document

### Managing Donor Agencies
- **Status**: Track if the agency is Active, Inactive, Under Review, or Suspended
- **Priority**: Set priority level for follow-up
- **Featured**: Mark important agencies as featured
- **Follow-up**: Set next follow-up dates and track contact history

### Useful Functions
- **Mark Contact Made**: Update last contact date
- **Schedule Follow-up**: Set next follow-up date
- **Get Agencies by Focus**: Filter agencies by funding focus area
- **Get High Priority Agencies**: View high-priority agencies
- **Get Due Follow-ups**: View agencies due for follow-up

## Sample Data

The doctype includes sample data for major donor agencies including:
- UNESCO Nigeria
- UNICEF Nigeria
- World Bank Nigeria
- Bill & Melinda Gates Foundation
- Ford Foundation
- Save the Children Nigeria
- MTN Foundation
- Dangote Foundation
- UBEC (Universal Basic Education Commission)
- Access Bank Foundation

## Importing Sample Data

To import the sample data, run the import script:

```bash
cd /home/frappe/frappe-bench/apps/one_app/one_app/one_school_app/doctype/one_donor_agency/
python import_sample_data.py
```

## Field Descriptions

### Required Fields
- **Agency Name**: Must be unique
- **Agency Type**: Select from predefined options
- **Status**: Active, Inactive, Under Review, or Suspended

### Optional Fields
- **Contact Person**: Primary contact at the agency
- **Designation**: Job title of the contact person
- **Phone**: Contact phone number (formatted automatically)
- **Email**: Contact email address
- **Website**: Agency website URL
- **Address**: Complete address information
- **Funding Focus**: Areas of interest (multi-select)
- **Funding Range**: Typical funding amounts
- **Currency**: Preferred currency
- **Application Process**: How to apply
- **Requirements**: Eligibility criteria
- **Deadlines**: Application deadlines
- **Description**: Detailed description of the agency
- **Partnership History**: Previous collaborations
- **Success Stories**: Notable achievements
- **Notes**: Internal notes
- **Priority**: High, Medium, or Low
- **Last Contact Date**: When last contacted
- **Next Follow-up**: When to follow up next
- **Featured**: Mark as featured agency

## Best Practices

1. **Regular Updates**: Keep contact information and follow-up dates current
2. **Priority Management**: Use priority levels to focus on high-value agencies
3. **Follow-up Tracking**: Set and maintain follow-up schedules
4. **Documentation**: Keep detailed notes about interactions and requirements
5. **Status Management**: Update status based on current relationship
6. **Featured Agencies**: Mark your most important partners as featured

## Integration

This DocType can be integrated with:
- **Donations**: Link donations to donor agencies
- **Projects**: Track projects funded by specific agencies
- **Volunteers**: Connect volunteers with agency contacts
- **Schools**: Link schools to funding sources

## Customization

The DocType can be customized by:
- Adding new fields for specific needs
- Modifying field options
- Adding custom validation rules
- Creating custom reports and dashboards
- Integrating with external systems

## Support

For questions or issues with this DocType, contact the system administrator or refer to the Frappe documentation.
