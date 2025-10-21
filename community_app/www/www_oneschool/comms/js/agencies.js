// Agencies Management JavaScript
class AgenciesManager {
    constructor() {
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
        this.setupEventListeners();
    }

    checkAuthentication() {
        const token = localStorage.getItem('auth_token');
        if (!token) {
            window.location.href = 'auth.html';
        }
    }

    setupEventListeners() {
        // Search functionality
        document.getElementById('search-agencies').addEventListener('input', (e) => {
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
            this.showLoading('agencies-list');
            
            // Simulate API call - replace with actual Frappe API
            const agencies = await this.fetchAgencies();
            this.agencies = agencies;
            this.updateStatistics(agencies);
            this.renderAgencies(agencies);
        } catch (error) {
            console.error('Error loading agencies:', error);
        }
    }

    async fetchAgencies() {
        try {
            const response = await fetch('/api/method/comms.api.get_agencies_list?limit=100');
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            // Transform the data to match the expected format
            return (data.data || []).map(agency => ({
                id: agency.name,
                name: agency.agency_name,
                type: agency.agency_type || 'International NGO',
                contact_person: agency.contact_person || 'Unknown',
                email: agency.email || 'No email',
                phone: agency.phone || 'No phone',
                website: agency.website || 'No website',
                status: agency.status || 'Active',
                priority: agency.priority || 'Medium',
                funding_focus: agency.focus_areas ? agency.focus_areas.split(',') : ['Education'],
                funding_range: agency.typical_funding_range || 'Not specified',
                currency: agency.currency || 'NGN (Naira)',
                last_contact: agency.last_contact || agency.modified,
                next_followup: agency.next_followup || null
            }));
        } catch (error) {
            console.error('Error fetching agencies:', error);
            // Return fallback data
            return [
                {
                    id: 'AGENCY-001',
                    name: 'UNESCO Nigeria',
                    type: 'International NGO',
                    contact_person: 'Dr. Ydo Yao',
                    email: 'y.yao@unesco.org',
                    phone: '+234-XXX-XXX-XXXX',
                    website: 'https://www.unesco.org',
                    status: 'Active',
                    priority: 'High',
                    funding_focus: ['Education', 'Infrastructure'],
                    funding_range: '₦5,000,000 - ₦10,000,000',
                    currency: 'NGN (Naira)',
                    last_contact: '2024-12-15',
                    next_followup: '2024-12-22'
                }
            ];
        }
    }

    updateStatistics(agencies) {
        const total = agencies.length;
        const active = agencies.filter(a => a.status === 'Active').length;
        const highPriority = agencies.filter(a => a.priority === 'High').length;
        const dueFollowup = agencies.filter(a => {
            if (!a.next_followup) return false;
            const today = new Date();
            const followupDate = new Date(a.next_followup);
            return followupDate <= today;
        }).length;

        document.getElementById('total-agencies').textContent = total;
        document.getElementById('active-agencies').textContent = active;
        document.getElementById('high-priority').textContent = highPriority;
        document.getElementById('due-followup').textContent = dueFollowup;
    }

    renderAgencies(agencies) {
        const container = document.getElementById('agencies-list');
        
        if (agencies.length === 0) {
            container.innerHTML = '<p class="text-muted text-center py-4">No agencies found</p>';
            return;
        }

        const html = agencies.map(agency => `
            <div class="agency-card">
                <div class="row align-items-center">
                    <div class="col-md-4">
                        <div class="agency-name">${agency.name}</div>
                        <div class="agency-type">
                            <i class="fas fa-building me-1"></i> ${agency.type}
                        </div>
                        <div class="contact-info">
                            <i class="fas fa-user me-1"></i> ${agency.contact_person}<br>
                            <i class="fas fa-envelope me-1"></i> ${agency.email}<br>
                            <i class="fas fa-phone me-1"></i> ${agency.phone}
                        </div>
                    </div>
                    <div class="col-md-2">
                        <span class="badge status-${agency.status.toLowerCase().replace(' ', '-')}">${agency.status}</span>
                    </div>
                    <div class="col-md-2">
                        <span class="badge priority-${agency.priority.toLowerCase()}">${agency.priority}</span>
                    </div>
                    <div class="col-md-2">
                        <div class="text-muted">
                            <small>Focus: ${agency.funding_focus.join(', ')}</small><br>
                            <small>Range: ${agency.funding_range}</small>
                        </div>
                    </div>
                    <div class="col-md-2">
                        <div class="action-buttons">
                            <button class="btn btn-sm btn-primary" onclick="agenciesManager.viewAgencyDashboard(${agency.id})">
                                <i class="fas fa-tachometer-alt me-1"></i> Dashboard
                            </button>
                            <button class="btn btn-sm btn-outline-primary" onclick="agenciesManager.newCommunication(${agency.id})">
                                <i class="fas fa-envelope me-1"></i> Communication
                            </button>
                            <button class="btn btn-sm btn-outline-success" onclick="agenciesManager.newProposal(${agency.id})">
                                <i class="fas fa-file-alt me-1"></i> Proposal
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    applyFilters() {
        let filteredAgencies = this.agencies;

        // Apply search filter
        if (this.filters.search) {
            filteredAgencies = filteredAgencies.filter(agency =>
                agency.name.toLowerCase().includes(this.filters.search) ||
                agency.contact_person.toLowerCase().includes(this.filters.search) ||
                agency.email.toLowerCase().includes(this.filters.search) ||
                agency.type.toLowerCase().includes(this.filters.search)
            );
        }

        // Apply status filter
        if (this.filters.status) {
            filteredAgencies = filteredAgencies.filter(agency =>
                agency.status === this.filters.status
            );
        }

        // Apply priority filter
        if (this.filters.priority) {
            filteredAgencies = filteredAgencies.filter(agency =>
                agency.priority === this.filters.priority
            );
        }

        // Apply type filter
        if (this.filters.type) {
            filteredAgencies = filteredAgencies.filter(agency =>
                agency.type === this.filters.type
            );
        }

        this.renderAgencies(filteredAgencies);
    }

    clearFilters() {
        document.getElementById('search-agencies').value = '';
        document.getElementById('filter-status').value = '';
        document.getElementById('filter-priority').value = '';
        document.getElementById('filter-type').value = '';
        
        this.filters = {
            search: '',
            status: '',
            priority: '',
            type: ''
        };
        
        this.renderAgencies(this.agencies);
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
    showNewAgencyModal() {
        const modal = new bootstrap.Modal(document.getElementById('newAgencyModal'));
        modal.show();
    }

    async saveAgency() {
        try {
            const formData = {
                name: document.getElementById('agency-name').value,
                type: document.getElementById('agency-type').value,
                contact_person: document.getElementById('contact-person').value,
                designation: document.getElementById('contact-designation').value,
                email: document.getElementById('agency-email').value,
                phone: document.getElementById('agency-phone').value,
                website: document.getElementById('agency-website').value,
                priority: document.getElementById('agency-priority').value,
                status: document.getElementById('agency-status').value,
                funding_focus: Array.from(document.getElementById('funding-focus').selectedOptions).map(option => option.value),
                funding_range: document.getElementById('funding-range').value,
                currency: document.getElementById('agency-currency').value
            };

            // Validate required fields
            if (!formData.name || !formData.type) {
                this.showToast('Please fill in all required fields', 'error');
                return;
            }

            this.showToast('Saving agency...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchSaveAgency(formData);
            
            bootstrap.Modal.getInstance(document.getElementById('newAgencyModal')).hide();
            this.showToast('Agency saved successfully!', 'success');
            
            // Reset form
            document.getElementById('newAgencyForm').reset();
            
            // Reload agencies
            this.loadAgencies();
            
        } catch (error) {
            console.error('Error saving agency:', error);
            this.showToast('Error saving agency', 'error');
        }
    }

    async fetchSaveAgency(formData) {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true, id: Date.now() });
            }, 1000);
        });
    }

    // Action functions
    viewAgencyDashboard(agencyId) {
        const agency = this.agencies.find(a => a.id === agencyId);
        if (agency) {
            this.showToast(`Opening dashboard for ${agency.name}`, 'info');
            // In a real implementation, this would open the agency dashboard
            // window.open(`/app/one-donor-agency/${agency.name}`, '_blank');
        }
    }

    newCommunication(agencyId) {
        const agency = this.agencies.find(a => a.id === agencyId);
        if (agency) {
            this.showToast(`Creating communication for ${agency.name}`, 'info');
            // In a real implementation, this would open the communication form
            // window.open(`correspondence.html?agency=${agency.name}`, '_blank');
        }
    }

    newProposal(agencyId) {
        const agency = this.agencies.find(a => a.id === agencyId);
        if (agency) {
            this.showToast(`Creating proposal for ${agency.name}`, 'info');
            // In a real implementation, this would open the proposal form
            // window.open(`proposals.html?agency=${agency.name}`, '_blank');
        }
    }

    logout() {
        localStorage.removeItem('auth_token');
        window.location.href = 'auth.html';
    }
}

// Initialize the agencies manager
const agenciesManager = new AgenciesManager();

// Global functions for HTML onclick events
function showNewAgencyModal() {
    agenciesManager.showNewAgencyModal();
}

function saveAgency() {
    agenciesManager.saveAgency();
}

function applyFilters() {
    agenciesManager.applyFilters();
}

function clearFilters() {
    agenciesManager.clearFilters();
}

function logout() {
    agenciesManager.logout();
}
