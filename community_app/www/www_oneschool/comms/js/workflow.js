// Workflow Management JavaScript
class WorkflowManager {
    constructor() {
        this.init();
    }

    init() {
        this.checkAuthentication();
        this.loadAutomationSettings();
    }

    checkAuthentication() {
        const token = localStorage.getItem('auth_token');
        if (!token) {
            window.location.href = 'auth.html';
        }
    }

    loadAutomationSettings() {
        // Load saved automation settings
        const settings = localStorage.getItem('automation_settings');
        if (settings) {
            const parsedSettings = JSON.parse(settings);
            document.getElementById('autoFollowup').checked = parsedSettings.autoFollowup;
            document.getElementById('escalateOverdue').checked = parsedSettings.escalateOverdue;
            document.getElementById('autoCreateTasks').checked = parsedSettings.autoCreateTasks;
            document.getElementById('assignTasks').checked = parsedSettings.assignTasks;
        }
    }

    showToast(message, type = 'info') {
        const toast = document.getElementById('toast');
        const toastMessage = document.getElementById('toast-message');
        
        toastMessage.textContent = message;
        
        // Update toast styling based on type
        const toastHeader = toast.querySelector('.toast-header');
        const icon = toastHeader.querySelector('i');
        
        icon.className = `fas me-2`;
        toastHeader.className = 'toast-header';
        
        switch (type) {
            case 'success':
                icon.className += ' fa-check-circle text-success';
                break;
            case 'error':
                icon.className += ' fa-exclamation-circle text-danger';
                break;
            case 'warning':
                icon.className += ' fa-exclamation-triangle text-warning';
                break;
            default:
                icon.className += ' fa-info-circle text-primary';
        }
        
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
    }

    async createInitialContactWorkflow() {
        try {
            this.showToast('Creating initial contact workflow...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchCreateInitialContactWorkflow();
            
            this.showToast('Initial contact workflow created successfully!', 'success');
        } catch (error) {
            console.error('Error creating workflow:', error);
            this.showToast('Error creating workflow', 'error');
        }
    }

    async fetchCreateInitialContactWorkflow() {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true });
            }, 1000);
        });
    }

    async createFollowUpWorkflow() {
        try {
            this.showToast('Creating follow-up workflow...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchCreateFollowUpWorkflow();
            
            this.showToast('Follow-up workflow created successfully!', 'success');
        } catch (error) {
            console.error('Error creating workflow:', error);
            this.showToast('Error creating workflow', 'error');
        }
    }

    async fetchCreateFollowUpWorkflow() {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true });
            }, 1000);
        });
    }

    async createProposalWorkflow() {
        try {
            this.showToast('Creating proposal workflow...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchCreateProposalWorkflow();
            
            this.showToast('Proposal workflow created successfully!', 'success');
        } catch (error) {
            console.error('Error creating workflow:', error);
            this.showToast('Error creating workflow', 'error');
        }
    }

    async fetchCreateProposalWorkflow() {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true });
            }, 1000);
        });
    }

    async createMeetingWorkflow() {
        try {
            this.showToast('Creating meeting workflow...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchCreateMeetingWorkflow();
            
            this.showToast('Meeting workflow created successfully!', 'success');
        } catch (error) {
            console.error('Error creating workflow:', error);
            this.showToast('Error creating workflow', 'error');
        }
    }

    async fetchCreateMeetingWorkflow() {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true });
            }, 1000);
        });
    }

    manageEmailTemplates() {
        this.showToast('Email templates management coming soon!', 'info');
    }

    manageProposalTemplates() {
        this.showToast('Proposal templates management coming soon!', 'info');
    }

    manageTaskTemplates() {
        this.showToast('Task templates management coming soon!', 'info');
    }

    saveAutomationSettings() {
        try {
            const settings = {
                autoFollowup: document.getElementById('autoFollowup').checked,
                escalateOverdue: document.getElementById('escalateOverdue').checked,
                autoCreateTasks: document.getElementById('autoCreateTasks').checked,
                assignTasks: document.getElementById('assignTasks').checked
            };

            localStorage.setItem('automation_settings', JSON.stringify(settings));
            this.showToast('Automation settings saved successfully!', 'success');
        } catch (error) {
            console.error('Error saving settings:', error);
            this.showToast('Error saving settings', 'error');
        }
    }

    logout() {
        localStorage.removeItem('auth_token');
        window.location.href = 'auth.html';
    }
}

// Initialize the workflow manager
const workflowManager = new WorkflowManager();

// Global functions for HTML onclick events
function createInitialContactWorkflow() {
    workflowManager.createInitialContactWorkflow();
}

function createFollowUpWorkflow() {
    workflowManager.createFollowUpWorkflow();
}

function createProposalWorkflow() {
    workflowManager.createProposalWorkflow();
}

function createMeetingWorkflow() {
    workflowManager.createMeetingWorkflow();
}

function manageEmailTemplates() {
    workflowManager.manageEmailTemplates();
}

function manageProposalTemplates() {
    workflowManager.manageProposalTemplates();
}

function manageTaskTemplates() {
    workflowManager.manageTaskTemplates();
}

function saveAutomationSettings() {
    workflowManager.saveAutomationSettings();
}

function logout() {
    workflowManager.logout();
}

