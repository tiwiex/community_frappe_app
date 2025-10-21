// Email Templates System for Communication Management
class EmailTemplates {
    constructor() {
        this.templates = {
            'initial_contact': {
                name: 'Initial Contact',
                subject: 'Partnership Opportunity - {{agency_name}}',
                body: `Dear {{contact_person}},

I hope this email finds you well. I am writing to introduce One School Initiative and explore potential partnership opportunities with {{agency_name}}.

ABOUT ONE SCHOOL INITIATIVE:
We are a non-profit organization committed to improving educational infrastructure and quality of education in Nigeria, particularly in underserved communities.

OUR MISSION:
To create conducive learning environments that enable students to reach their full potential through modern infrastructure, quality teaching, and community engagement.

POTENTIAL COLLABORATION:
We believe there could be significant synergies between our goals and {{agency_name}}'s mission in Nigeria. We would be grateful for the opportunity to discuss how we might collaborate to advance education in Nigeria.

We would appreciate the opportunity to schedule a brief meeting or call to discuss potential partnership opportunities.

Looking forward to your response.

Best regards,
One School Initiative Team
{{signature}}`
            },
            
            'follow_up': {
                name: 'Follow-up',
                subject: 'Follow-up: {{previous_subject}}',
                body: `Dear {{contact_person}},

I hope you are doing well. I am following up on our previous communication regarding {{previous_subject}}.

We remain very interested in exploring partnership opportunities with {{agency_name}} and would appreciate the opportunity to discuss this further.

Please let us know your availability for a brief meeting or call in the coming weeks.

Thank you for your time and consideration.

Best regards,
One School Initiative Team
{{signature}}`
            },
            
            'proposal_submission': {
                name: 'Proposal Submission',
                subject: 'Funding Proposal: {{project_name}}',
                body: `Dear {{contact_person}},

I hope this email finds you well. I am writing to formally submit our funding proposal for the {{project_name}} project.

PROJECT SUMMARY:
{{project_description}}

FUNDING REQUEST:
We are requesting {{requested_amount}} for a {{project_duration}}-month project that will directly benefit {{target_beneficiaries}} students and community members.

COMMUNITY IMPACT:
This project will not only improve educational infrastructure but also serve as a model for educational development in the community.

We believe this project aligns perfectly with {{agency_name}}'s mission and would be grateful for your consideration and support.

I have attached the detailed project proposal for your review. Please let me know if you need any additional information or clarification.

Thank you for your time and consideration.

Best regards,
One School Initiative Team
{{signature}}`
            },
            
            'meeting_request': {
                name: 'Meeting Request',
                subject: 'Meeting Request - Partnership Discussion',
                body: `Dear {{contact_person}},

Following our recent correspondence, we would like to request a formal meeting to discuss our proposed partnership with {{agency_name}}.

MEETING OBJECTIVES:
• Present our organization's mission and current projects
• Discuss potential collaboration opportunities
• Explore funding and partnership possibilities
• Answer any questions you may have

We are flexible with timing and can accommodate your schedule. Please let us know your preferred date and time.

We look forward to the opportunity to meet with you and discuss how we can work together to advance education in Nigeria.

Best regards,
One School Initiative Team
{{signature}}`
            },
            
            'thank_you': {
                name: 'Thank You',
                subject: 'Thank You - {{meeting_subject}}',
                body: `Dear {{contact_person}},

Thank you for the productive {{meeting_type}} yesterday. We were very encouraged by your positive response to our {{project_name}} proposal.

As discussed, we will prepare a detailed project proposal and submit it for your review within the next two weeks. We will also include the specific deliverables and timeline we discussed.

We look forward to continuing our partnership discussions and are excited about the potential impact we can achieve together.

Thank you again for your time and consideration.

Best regards,
One School Initiative Team
{{signature}}`
            },
            
            'reminder': {
                name: 'Reminder',
                subject: 'Reminder: {{subject}}',
                body: `Dear {{contact_person}},

I hope you are doing well. This is a friendly reminder regarding our {{subject}}.

{{reminder_message}}

We would appreciate your response at your earliest convenience.

Thank you for your time and consideration.

Best regards,
One School Initiative Team
{{signature}}`
            },
            
            'infrastructure_proposal': {
                name: 'Infrastructure Proposal Template',
                subject: 'Infrastructure Development Proposal - {{school_name}}',
                body: `Dear {{contact_person}},

I hope this email finds you well. I am writing to formally submit our funding proposal for the {{school_name}} Infrastructure Development project.

PROJECT OVERVIEW:
This project aims to transform the learning environment at {{school_name}} by developing modern infrastructure that provides a comfortable and conducive atmosphere for effective learning.

PROJECT OBJECTIVES:
• Renovate and modernize existing classroom buildings
• Construct new learning facilities including science laboratories and computer center
• Improve school infrastructure including library, staff rooms, and administrative offices
• Enhance outdoor learning spaces and recreational facilities
• Implement modern sanitation and water supply systems
• Install modern educational technology and equipment

TARGET BENEFICIARIES:
• {{student_count}} students currently enrolled at {{school_name}}
• {{staff_count}} teaching and administrative staff
• {{community_count}} community members in the surrounding area

EXPECTED OUTCOMES:
• Improved learning environment leading to better academic performance
• Enhanced teacher productivity and job satisfaction
• Increased student enrollment and retention rates
• Better community engagement and support for education
• Modern facilities that meet 21st-century educational standards

FUNDING REQUEST:
We are requesting {{requested_amount}} for a {{project_duration}}-month project that will directly benefit {{target_beneficiaries}} students and community members.

SUSTAINABILITY:
The project includes capacity building for school management to maintain the infrastructure and ensure long-term sustainability.

We believe this project aligns perfectly with {{agency_name}}'s mission and would be grateful for your consideration and support.

I have attached the detailed project proposal for your review. Please let me know if you need any additional information or clarification.

Thank you for your time and consideration.

Best regards,
One School Initiative Team
{{signature}}`
            }
        };
        
        this.defaultSignature = `
One School Initiative
Email: info@oneschoolinitiative.org
Phone: +234-XXX-XXX-XXXX
Website: www.oneschoolinitiative.org
Address: [Your Address], Ibadan, Oyo State, Nigeria`;
    }
    
    getTemplate(templateName) {
        return this.templates[templateName] || null;
    }
    
    getAllTemplates() {
        return Object.keys(this.templates).map(key => ({
            id: key,
            name: this.templates[key].name,
            subject: this.templates[key].subject,
            body: this.templates[key].body
        }));
    }
    
    processTemplate(templateName, variables = {}) {
        const template = this.getTemplate(templateName);
        if (!template) {
            throw new Error(`Template '${templateName}' not found`);
        }
        
        let subject = template.subject;
        let body = template.body;
        
        // Add default signature if not provided
        if (!variables.signature) {
            variables.signature = this.defaultSignature;
        }
        
        // Replace variables in subject and body
        Object.keys(variables).forEach(key => {
            const placeholder = `{{${key}}}`;
            subject = subject.replace(new RegExp(placeholder, 'g'), variables[key] || '');
            body = body.replace(new RegExp(placeholder, 'g'), variables[key] || '');
        });
        
        return {
            subject: subject,
            body: body
        };
    }
    
    getTemplateVariables(templateName) {
        const template = this.getTemplate(templateName);
        if (!template) {
            return [];
        }
        
        const variables = new Set();
        const subject = template.subject;
        const body = template.body;
        
        // Extract variables from subject and body
        const matches = [...subject.matchAll(/\{\{(\w+)\}\}/g), ...body.matchAll(/\{\{(\w+)\}\}/g)];
        matches.forEach(match => {
            variables.add(match[1]);
        });
        
        return Array.from(variables);
    }
    
    createCustomTemplate(name, subject, body) {
        const templateId = name.toLowerCase().replace(/\s+/g, '_');
        this.templates[templateId] = {
            name: name,
            subject: subject,
            body: body
        };
        return templateId;
    }
    
    updateTemplate(templateId, name, subject, body) {
        if (this.templates[templateId]) {
            this.templates[templateId] = {
                name: name,
                subject: subject,
                body: body
            };
            return true;
        }
        return false;
    }
    
    deleteTemplate(templateId) {
        if (this.templates[templateId]) {
            delete this.templates[templateId];
            return true;
        }
        return false;
    }
}

// Initialize email templates
const emailTemplates = new EmailTemplates();

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = EmailTemplates;
}
