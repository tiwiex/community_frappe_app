// Communication Management System Configuration
const CommunicationConfig = {
    // Authentication Settings
    auth: {
        password: 'OneSchool2024!', // Change this to your desired password
        maxAttempts: 5,
        lockoutTime: 15 * 60 * 1000, // 15 minutes in milliseconds
        sessionTimeout: 8 * 60 * 60 * 1000, // 8 hours in milliseconds
        tokenName: 'auth_token',
        timeName: 'auth_time'
    },

    // API Settings
    api: {
        baseUrl: '/api/method/',
        timeout: 30000, // 30 seconds
        retryAttempts: 3,
        retryDelay: 1000 // 1 second
    },

    // Dashboard Settings
    dashboard: {
        refreshInterval: 30000, // 30 seconds
        maxRecentItems: 10,
        maxUpcomingDeadlines: 5,
        maxOverdueFollowups: 5
    },

    // Communication Settings
    communications: {
        defaultFollowUpDays: 7,
        maxContentLength: 5000,
        allowedFileTypes: ['pdf', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png'],
        maxFileSize: 10 * 1024 * 1024, // 10MB
        autoSaveInterval: 30000 // 30 seconds
    },

    // Proposal Settings
    proposals: {
        defaultDeadlineDays: 30,
        maxBudgetItems: 50,
        defaultCurrency: 'NGN (Naira)',
        supportedCurrencies: [
            'NGN (Naira)',
            'USD (US Dollar)',
            'EUR (Euro)',
            'GBP (British Pound)'
        ]
    },

    // Workflow Settings
    workflow: {
        autoCreateTasks: true,
        taskPriorityMapping: {
            'Low': 'Low',
            'Medium': 'Medium',
            'High': 'High',
            'Urgent': 'High'
        },
        defaultTaskAssignee: 'Administrator'
    },

    // Email Settings
    email: {
        templates: {
            'Initial Contact': {
                subject: 'Introduction - One School Initiative Partnership Opportunity',
                content: `Dear {contact_person},

I hope this email finds you well. I am writing to introduce the One School Initiative, a non-profit organization dedicated to improving education in Nigeria through school infrastructure development, teacher training, and student support programs.

We are reaching out to explore potential partnership opportunities with {agency_name}. Your organization's commitment to {funding_focus} aligns perfectly with our mission to transform education in underserved communities.

We would be grateful for the opportunity to discuss how we might work together to create lasting impact in Nigerian schools.

Thank you for your time and consideration.

Best regards,
One School Initiative Team`
            },
            'Follow-up': {
                subject: 'Follow-up: Partnership Discussion - One School Initiative',
                content: `Dear {contact_person},

I hope you are doing well. I wanted to follow up on our previous correspondence regarding potential partnership opportunities between One School Initiative and {agency_name}.

We remain very interested in exploring how we might collaborate to improve education outcomes in Nigeria. We would appreciate the opportunity to discuss this further at your convenience.

Please let us know if you would like to schedule a call or meeting to explore potential collaboration.

Thank you for your time.

Best regards,
One School Initiative Team`
            },
            'Thank You': {
                subject: 'Thank You - One School Initiative',
                content: `Dear {contact_person},

Thank you for taking the time to meet with us and discuss potential partnership opportunities between One School Initiative and {agency_name}.

We are very excited about the possibility of working together to improve education in Nigeria. We will follow up with you soon with more detailed information about our programs and how we might collaborate.

We look forward to hearing from you.

Best regards,
One School Initiative Team`
            },
            'Proposal Submission': {
                subject: 'Proposal Submission: {proposal_title}',
                content: `Dear {contact_person},

We are pleased to submit our proposal for {proposal_title} to {agency_name}.

This proposal outlines our plan to improve education outcomes in Nigeria through our partnership with your organization. We believe this collaboration will create significant impact in the communities we serve.

We look forward to your review and feedback.

Best regards,
One School Initiative Team`
            }
        },
        defaultFrom: 'noreply@oneschool.org.ng',
        defaultReplyTo: 'info@oneschool.org.ng'
    },

    // UI Settings
    ui: {
        theme: {
            primary: '#2c5aa0',
            secondary: '#f8f9fa',
            accent: '#28a745',
            warning: '#ffc107',
            danger: '#dc3545',
            info: '#17a2b8'
        },
        animations: {
            enabled: true,
            duration: 300
        },
        pagination: {
            itemsPerPage: 20,
            maxVisiblePages: 5
        }
    },

    // Notification Settings
    notifications: {
        enabled: true,
        types: {
            success: {
                icon: 'check-circle',
                color: 'success',
                duration: 3000
            },
            error: {
                icon: 'exclamation-circle',
                color: 'danger',
                duration: 5000
            },
            warning: {
                icon: 'exclamation-triangle',
                color: 'warning',
                duration: 4000
            },
            info: {
                icon: 'info-circle',
                color: 'info',
                duration: 3000
            }
        }
    },

    // Security Settings
    security: {
        enableCSP: true,
        enableHSTS: true,
        enableXSSProtection: true,
        allowedOrigins: [
            'https://oneschool.org.ng',
            'https://www.oneschool.org.ng',
            'http://localhost:8000',
            'http://127.0.0.1:8000'
        ]
    },

    // Logging Settings
    logging: {
        enabled: true,
        level: 'info', // debug, info, warn, error
        maxLogEntries: 1000,
        logToConsole: true,
        logToServer: false
    },

    // Feature Flags
    features: {
        enableWorkflowAutomation: true,
        enableEmailIntegration: true,
        enableFileAttachments: true,
        enableRealTimeUpdates: false,
        enableAdvancedAnalytics: true,
        enableBulkOperations: true,
        enableExportFunctionality: true,
        enableImportFunctionality: true
    },

    // Validation Rules
    validation: {
        email: {
            pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
            message: 'Please enter a valid email address'
        },
        phone: {
            pattern: /^[\+]?[1-9][\d]{0,15}$/,
            message: 'Please enter a valid phone number'
        },
        url: {
            pattern: /^https?:\/\/.+/,
            message: 'Please enter a valid URL'
        },
        required: {
            message: 'This field is required'
        },
        minLength: {
            message: 'Minimum length is {min} characters'
        },
        maxLength: {
            message: 'Maximum length is {max} characters'
        }
    },

    // Error Messages
    errors: {
        network: 'Network error. Please check your connection and try again.',
        timeout: 'Request timeout. Please try again.',
        unauthorized: 'You are not authorized to perform this action.',
        forbidden: 'Access denied. Please contact your administrator.',
        notFound: 'The requested resource was not found.',
        serverError: 'Server error. Please try again later.',
        validationError: 'Please check your input and try again.',
        authenticationError: 'Authentication failed. Please log in again.',
        sessionExpired: 'Your session has expired. Please log in again.',
        accountLocked: 'Your account has been locked due to multiple failed attempts.',
        fileTooLarge: 'File size exceeds the maximum allowed size.',
        invalidFileType: 'File type is not supported.',
        quotaExceeded: 'Storage quota exceeded. Please contact your administrator.'
    },

    // Success Messages
    success: {
        saved: 'Changes saved successfully!',
        created: 'Record created successfully!',
        updated: 'Record updated successfully!',
        deleted: 'Record deleted successfully!',
        sent: 'Message sent successfully!',
        uploaded: 'File uploaded successfully!',
        exported: 'Data exported successfully!',
        imported: 'Data imported successfully!',
        authenticated: 'Authentication successful!',
        loggedOut: 'Logged out successfully!'
    },

    // Default Values
    defaults: {
        correspondence: {
            type: 'Follow-up',
            method: 'Email',
            direction: 'Outgoing',
            priority: 'Medium',
            status: 'Draft',
            followUpDays: 7
        },
        proposal: {
            type: 'Project Proposal',
            currency: 'NGN (Naira)',
            priority: 'Medium',
            status: 'Draft',
            deadlineDays: 30
        },
        agency: {
            type: 'International NGO',
            status: 'Active',
            priority: 'Medium',
            currency: 'NGN (Naira)'
        }
    },

    // Status Mappings
    statusMappings: {
        correspondence: {
            'Draft': { color: 'secondary', icon: 'edit' },
            'Sent': { color: 'info', icon: 'paper-plane' },
            'Delivered': { color: 'primary', icon: 'check' },
            'Read': { color: 'success', icon: 'eye' },
            'Replied': { color: 'success', icon: 'reply' },
            'Closed': { color: 'secondary', icon: 'times' }
        },
        proposal: {
            'Draft': { color: 'secondary', icon: 'edit' },
            'Submitted': { color: 'info', icon: 'paper-plane' },
            'Under Review': { color: 'warning', icon: 'clock' },
            'Approved': { color: 'success', icon: 'check' },
            'Rejected': { color: 'danger', icon: 'times' },
            'Withdrawn': { color: 'secondary', icon: 'undo' }
        },
        agency: {
            'Active': { color: 'success', icon: 'check-circle' },
            'Inactive': { color: 'secondary', icon: 'pause-circle' },
            'Under Review': { color: 'warning', icon: 'clock' },
            'Suspended': { color: 'danger', icon: 'ban' }
        }
    },

    // Priority Mappings
    priorityMappings: {
        'Low': { color: 'info', icon: 'arrow-down' },
        'Medium': { color: 'warning', icon: 'minus' },
        'High': { color: 'danger', icon: 'arrow-up' },
        'Urgent': { color: 'danger', icon: 'exclamation' }
    }
};

// Export configuration for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CommunicationConfig;
} else if (typeof window !== 'undefined') {
    window.CommunicationConfig = CommunicationConfig;
}

