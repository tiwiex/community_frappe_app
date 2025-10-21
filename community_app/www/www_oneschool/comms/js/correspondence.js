// Correspondence Management JavaScript
class CorrespondenceManager {
    constructor() {
        this.correspondences = [];
        this.agencies = [];
        this.filters = {
            search: '',
            status: '',
            priority: '',
            type: ''
        };
        this.init();
    }

    init() {
        this.checkAuthentication();
        this.loadAgencies();
        this.loadCorrespondences();
        this.setupEventListeners();
    }

    checkAuthentication() {
        const token = localStorage.getItem('auth_token');
        if (!token) {
            window.location.href = 'auth.html';
        }
    }

    setupEventListeners() {
        // Follow-up checkbox toggle
        document.getElementById('correspondence-followup').addEventListener('change', (e) => {
            const followupContainer = document.getElementById('followup-date-container');
            if (e.target.checked) {
                followupContainer.style.display = 'block';
                const today = new Date();
                const nextWeek = new Date(today.getTime() + 7 * 24 * 60 * 60 * 1000);
                document.getElementById('correspondence-followup-date').value = nextWeek.toISOString().split('T')[0];
            } else {
                followupContainer.style.display = 'none';
            }
        });

        // Search functionality
        document.getElementById('search-correspondence').addEventListener('input', (e) => {
            this.filters.search = e.target.value.toLowerCase();
            this.applyFilters();
        });

        // Filter changes
        document.getElementById('filter-status').addEventListener('change', (e) => {
            this.filters.status = e.target.value;
            this.applyFilters();
        });

        document.getElementById('filter-priority').addEventListener('change', (e) => {
            this.filters.priority = e.target.value;
            this.applyFilters();
        });

        document.getElementById('filter-type').addEventListener('change', (e) => {
            this.filters.type = e.target.value;
            this.applyFilters();
        });
    }

    async loadAgencies() {
        try {
            // Simulate API call - replace with actual Frappe API
            const agencies = await this.fetchAgencies();
            this.agencies = agencies;
            this.populateAgencySelect();
        } catch (error) {
            console.error('Error loading agencies:', error);
        }
    }

    async fetchAgencies() {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve([
                    { name: 'UNESCO Nigeria', agency_name: 'UNESCO Nigeria' },
                    { name: 'UNICEF Nigeria', agency_name: 'UNICEF Nigeria' },
                    { name: 'World Bank Nigeria', agency_name: 'World Bank Nigeria' },
                    { name: 'USAID Nigeria', agency_name: 'USAID Nigeria' },
                    { name: 'DFID Nigeria', agency_name: 'DFID Nigeria' }
                ]);
            }, 500);
        });
    }

    populateAgencySelect() {
        const select = document.getElementById('correspondence-agency');
        select.innerHTML = '<option value="">Select Agency</option>';
        
        this.agencies.forEach(agency => {
            const option = document.createElement('option');
            option.value = agency.name;
            option.textContent = agency.agency_name;
            select.appendChild(option);
        });
    }

    async loadCorrespondences() {
        try {
            this.showLoading('correspondence-list');
            
            // Simulate API call - replace with actual Frappe API
            const correspondences = await this.fetchCorrespondences();
            this.correspondences = correspondences;
            this.updateStatistics(correspondences);
            this.renderCorrespondences(correspondences);
        } catch (error) {
            console.error('Error loading correspondences:', error);
        }
    }

    async fetchCorrespondences() {
        try {
            const response = await fetch('/api/method/comms.api.get_correspondence_list?limit=50');
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            // Transform the data to match the expected format
            return (data.data || []).map(corr => ({
                id: corr.name,
                agency: corr.donor_agency,
                subject: corr.subject,
                type: corr.correspondence_type,
                status: corr.status,
                priority: corr.priority,
                date: corr.created,
                assigned: corr.created_by,
                method: 'Email', // Default value
                direction: 'Outgoing', // Default value
                followup_date: null, // Will be calculated if needed
                days_remaining: null // Will be calculated if needed
            }));
        } catch (error) {
            console.error('Error fetching correspondences:', error);
            // Return fallback data
            return [
                {
                    id: 'CORR-001',
                    agency: 'UNESCO Nigeria',
                    subject: 'Partnership Discussion - Education Initiative',
                    type: 'Initial Contact',
                    status: 'Replied',
                    priority: 'High',
                    date: '2024-12-19',
                    assigned: 'Administrator',
                    method: 'Email',
                    direction: 'Outgoing',
                    followup_date: '2024-12-26',
                    days_remaining: 7
                }
            ];
        }
    }

    updateStatistics(correspondences) {
        const total = correspondences.length;
        const pendingFollowups = correspondences.filter(c => c.followup_date && c.status !== 'Closed').length;
        const replied = correspondences.filter(c => c.status === 'Replied').length;
        const responseRate = total > 0 ? Math.round((replied / total) * 100) : 0;
        const overdue = correspondences.filter(c => {
            if (!c.followup_date) return false;
            const today = new Date();
            const followupDate = new Date(c.followup_date);
            return followupDate < today && c.status !== 'Closed';
        }).length;

        document.getElementById('total-communications').textContent = total;
        document.getElementById('pending-followups').textContent = pendingFollowups;
        document.getElementById('response-rate').textContent = responseRate + '%';
        document.getElementById('overdue-items').textContent = overdue;
    }

    renderCorrespondences(correspondences) {
        const container = document.getElementById('correspondence-list');
        
        if (correspondences.length === 0) {
            container.innerHTML = '<p class="text-muted text-center py-4">No communications found</p>';
            return;
        }

        const html = correspondences.map(comm => `
            <div class="correspondence-item">
                <div class="row align-items-center">
                    <div class="col-md-4">
                        <div class="correspondence-title">${comm.subject}</div>
                        <div class="correspondence-meta">
                            <i class="fas fa-building me-1"></i> ${comm.agency} • 
                            <i class="fas fa-tag me-1"></i> ${comm.type} • 
                            <i class="fas fa-calendar me-1"></i> ${comm.date}
                        </div>
                        ${this.renderFollowupWarning(comm)}
                    </div>
                    <div class="col-md-2">
                        <span class="badge status-${comm.status.toLowerCase().replace(' ', '-')}">${comm.status}</span>
                    </div>
                    <div class="col-md-2">
                        <span class="badge priority-${comm.priority.toLowerCase()}">${comm.priority}</span>
                    </div>
                    <div class="col-md-2">
                        <div class="text-muted">
                            <small>${comm.method} • ${comm.direction}</small><br>
                            <small>Assigned: ${comm.assigned}</small>
                        </div>
                    </div>
                    <div class="col-md-2">
                        <div class="btn-group">
                            <button class="btn btn-sm btn-outline-primary" onclick="correspondenceManager.viewCorrespondence(${comm.id})">
                                <i class="fas fa-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-secondary" onclick="correspondenceManager.editCorrespondence(${comm.id})">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-success" onclick="correspondenceManager.sendCorrespondence(${comm.id})">
                                <i class="fas fa-paper-plane"></i>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    renderFollowupWarning(comm) {
        if (comm.days_remaining !== null && comm.days_remaining <= 3) {
            return `
                <div class="alert alert-warning alert-sm mt-2">
                    <i class="fas fa-exclamation-triangle me-1"></i>
                    ${comm.days_remaining <= 0 ? 'Follow-up overdue!' : `${comm.days_remaining} days until follow-up`}
                </div>
            `;
        }
        return '';
    }

    applyFilters() {
        let filteredCorrespondences = this.correspondences;

        // Apply search filter
        if (this.filters.search) {
            filteredCorrespondences = filteredCorrespondences.filter(comm =>
                comm.subject.toLowerCase().includes(this.filters.search) ||
                comm.agency.toLowerCase().includes(this.filters.search) ||
                comm.type.toLowerCase().includes(this.filters.search)
            );
        }

        // Apply status filter
        if (this.filters.status) {
            filteredCorrespondences = filteredCorrespondences.filter(comm =>
                comm.status === this.filters.status
            );
        }

        // Apply priority filter
        if (this.filters.priority) {
            filteredCorrespondences = filteredCorrespondences.filter(comm =>
                comm.priority === this.filters.priority
            );
        }

        // Apply type filter
        if (this.filters.type) {
            filteredCorrespondences = filteredCorrespondences.filter(comm =>
                comm.type === this.filters.type
            );
        }

        this.renderCorrespondences(filteredCorrespondences);
    }

    clearFilters() {
        document.getElementById('search-correspondence').value = '';
        document.getElementById('filter-status').value = '';
        document.getElementById('filter-priority').value = '';
        document.getElementById('filter-type').value = '';
        
        this.filters = {
            search: '',
            status: '',
            priority: '',
            type: ''
        };
        
        this.renderCorrespondences(this.correspondences);
    }

    showLoading(containerId) {
        const container = document.getElementById(containerId);
        container.innerHTML = `
            <div class="loading">
                <div class="spinner-border" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
            </div>
        `;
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

    // Modal functions
    showNewCorrespondenceModal() {
        const modal = new bootstrap.Modal(document.getElementById('newCorrespondenceModal'));
        modal.show();
    }

    async saveCorrespondence() {
        try {
            const formData = {
                agency: document.getElementById('correspondence-agency').value,
                type: document.getElementById('correspondence-type').value,
                subject: document.getElementById('correspondence-subject').value,
                method: document.getElementById('correspondence-method').value,
                direction: document.getElementById('correspondence-direction').value,
                content: document.getElementById('correspondence-content').value,
                priority: document.getElementById('correspondence-priority').value,
                assigned: document.getElementById('correspondence-assigned').value,
                followup: document.getElementById('correspondence-followup').checked,
                followupDate: document.getElementById('correspondence-followup-date').value
            };

            // Validate required fields
            if (!formData.agency || !formData.type || !formData.subject || !formData.content) {
                this.showToast('Please fill in all required fields', 'error');
                return;
            }

            this.showToast('Saving communication...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchSaveCorrespondence(formData);
            
            bootstrap.Modal.getInstance(document.getElementById('newCorrespondenceModal')).hide();
            this.showToast('Communication saved successfully!', 'success');
            
            // Reset form
            document.getElementById('newCorrespondenceForm').reset();
            document.getElementById('followup-date-container').style.display = 'none';
            
            // Reload correspondences
            this.loadCorrespondences();
            
        } catch (error) {
            console.error('Error saving correspondence:', error);
            this.showToast('Error saving communication', 'error');
        }
    }

    async fetchSaveCorrespondence(formData) {
        try {
            const response = await fetch('/api/method/comms.api.create_correspondence', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });
            
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            return data;
        } catch (error) {
            console.error('Error saving correspondence:', error);
            throw error;
        }
    }

    // Action functions
    viewCorrespondence(id) {
        this.showToast(`Viewing correspondence ${id}`, 'info');
    }

    editCorrespondence(id) {
        this.showToast(`Editing correspondence ${id}`, 'info');
    }

    async sendCorrespondence(id) {
        try {
            this.showToast('Sending communication...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchSendCorrespondence(id);
            
            this.showToast('Communication sent successfully!', 'success');
            this.loadCorrespondences();
        } catch (error) {
            console.error('Error sending correspondence:', error);
            this.showToast('Error sending communication', 'error');
        }
    }

    async fetchSendCorrespondence(id) {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true });
            }, 1000);
        });
    }

    showTemplateSelector() {
        const templates = emailTemplates.getAllTemplates();
        const container = document.getElementById('template-options');
        
        if (templates.length === 0) {
            container.innerHTML = `
                <div class="col-12">
                    <div class="text-center py-4">
                        <i class="fas fa-envelope-open-text fa-3x text-muted mb-3"></i>
                        <h5 class="text-muted">No templates available</h5>
                        <p class="text-muted">Create email templates to get started</p>
                        <a href="/comms/email-templates.html" class="btn btn-primary">
                            <i class="fas fa-plus me-2"></i>
                            Create Templates
                        </a>
                    </div>
                </div>
            `;
        } else {
            const html = templates.map(template => `
                <div class="col-md-6 mb-3">
                    <div class="card template-option" onclick="correspondenceManager.useTemplate('${template.id}')">
                        <div class="card-body">
                            <h6 class="card-title">${template.name}</h6>
                            <p class="card-text small text-muted">${template.subject}</p>
                            <div class="d-flex justify-content-between">
                                <small class="text-muted">Click to use</small>
                                <button class="btn btn-sm btn-outline-primary" onclick="event.stopPropagation(); correspondenceManager.previewTemplate('${template.id}')">
                                    <i class="fas fa-eye"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            `).join('');
            
            container.innerHTML = html;
        }
        
        const modal = new bootstrap.Modal(document.getElementById('templateSelectorModal'));
        modal.show();
    }
    
    useTemplate(templateId) {
        const template = emailTemplates.getTemplate(templateId);
        if (!template) return;
        
        // Get agency information for template variables
        const selectedAgency = document.getElementById('correspondence-agency').value;
        const agencyInfo = this.agencies.find(agency => agency.name === selectedAgency);
        
        // Prepare template variables
        const variables = {
            agency_name: agencyInfo ? agencyInfo.agency_name : '{{agency_name}}',
            contact_person: agencyInfo ? agencyInfo.contact_person : '{{contact_person}}',
            project_name: '{{project_name}}',
            requested_amount: '{{requested_amount}}',
            signature: emailTemplates.defaultSignature
        };
        
        // Process template
        const processedTemplate = emailTemplates.processTemplate(templateId, variables);
        
        // Fill form fields
        document.getElementById('correspondence-subject').value = processedTemplate.subject;
        document.getElementById('correspondence-content').value = processedTemplate.body;
        
        // Close modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('templateSelectorModal'));
        modal.hide();
        
        this.showToast('Template applied successfully', 'success');
    }
    
    previewTemplate(templateId) {
        const template = emailTemplates.getTemplate(templateId);
        if (!template) return;
        
        // Show preview in a simple alert for now
        const preview = `
Subject: ${template.subject}

Body:
${template.body.substring(0, 200)}...
        `;
        
        alert(preview);
    }
    
    logout() {
        localStorage.removeItem('auth_token');
        window.location.href = 'auth.html';
    }
}

// Initialize the correspondence manager
const correspondenceManager = new CorrespondenceManager();

// Global functions for HTML onclick events
function showNewCorrespondenceModal() {
    correspondenceManager.showNewCorrespondenceModal();
}

function saveCorrespondence() {
    correspondenceManager.saveCorrespondence();
}

function applyFilters() {
    correspondenceManager.applyFilters();
}

function clearFilters() {
    correspondenceManager.clearFilters();
}

function logout() {
    correspondenceManager.logout();
}
