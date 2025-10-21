// Proposals Management JavaScript
class ProposalsManager {
    constructor() {
        this.proposals = [];
        this.agencies = [];
        this.filters = {
            search: '',
            status: '',
            priority: '',
            agency: ''
        };
        this.init();
    }

    init() {
        this.checkAuthentication();
        this.loadAgencies();
        this.loadProposals();
        this.setupEventListeners();
        this.setDefaultDates();
    }

    checkAuthentication() {
        const token = localStorage.getItem('auth_token');
        if (!token) {
            window.location.href = 'auth.html';
        }
    }

    setupEventListeners() {
        // Search functionality
        document.getElementById('search-proposals').addEventListener('input', (e) => {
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

        document.getElementById('filter-agency').addEventListener('change', (e) => {
            this.filters.agency = e.target.value;
            this.applyFilters();
        });
    }

    setDefaultDates() {
        const today = new Date().toISOString().split('T')[0];
        const nextMonth = new Date();
        nextMonth.setMonth(nextMonth.getMonth() + 1);
        const nextMonthStr = nextMonth.toISOString().split('T')[0];

        document.getElementById('submission-date').value = today;
        document.getElementById('proposal-deadline').value = nextMonthStr;
    }

    async loadAgencies() {
        try {
            // Simulate API call - replace with actual Frappe API
            const agencies = await this.fetchAgencies();
            this.agencies = agencies;
            this.populateAgencySelects();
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

    populateAgencySelects() {
        // Populate proposal agency select
        const proposalSelect = document.getElementById('proposal-agency');
        proposalSelect.innerHTML = '<option value="">Select Agency</option>';
        
        // Populate filter agency select
        const filterSelect = document.getElementById('filter-agency');
        filterSelect.innerHTML = '<option value="">All Agencies</option>';

        this.agencies.forEach(agency => {
            const option1 = document.createElement('option');
            option1.value = agency.name;
            option1.textContent = agency.agency_name;
            proposalSelect.appendChild(option1);

            const option2 = document.createElement('option');
            option2.value = agency.name;
            option2.textContent = agency.agency_name;
            filterSelect.appendChild(option2);
        });
    }

    async loadProposals() {
        try {
            this.showLoading('proposals-list');
            
            // Simulate API call - replace with actual Frappe API
            const proposals = await this.fetchProposals();
            this.proposals = proposals;
            this.updateStatistics(proposals);
            this.renderProposals(proposals);
        } catch (error) {
            console.error('Error loading proposals:', error);
        }
    }

    async fetchProposals() {
        try {
            const response = await fetch('/api/method/comms.api.get_proposals_list?limit=50');
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            // Transform the data to match the expected format
            return (data.data || []).map(proposal => ({
                id: proposal.name,
                title: proposal.title,
                agency: proposal.donor_agency,
                type: proposal.proposal_type || 'Project Proposal',
                status: proposal.status,
                priority: proposal.priority || 'Medium',
                amount: proposal.proposal_amount || 0,
                currency: proposal.currency || 'NGN (Naira)',
                submission_date: proposal.submission_date || proposal.created,
                deadline: proposal.deadline || null,
                days_remaining: this.calculateDaysRemaining(proposal.deadline),
                project_manager: proposal.created_by
            }));
        } catch (error) {
            console.error('Error fetching proposals:', error);
            // Return fallback data
            return [
                {
                    id: 'PROP-001',
                    title: 'Education Infrastructure Development',
                    agency: 'UNESCO Nigeria',
                    type: 'Project Proposal',
                    status: 'Under Review',
                    priority: 'High',
                    amount: 10000000,
                    currency: 'NGN (Naira)',
                    submission_date: '2024-12-15',
                    deadline: '2024-12-25',
                    days_remaining: 6,
                    project_manager: 'Administrator'
                }
            ];
        }
    }
    
    calculateDaysRemaining(deadline) {
        if (!deadline) return null;
        const today = new Date();
        const deadlineDate = new Date(deadline);
        const diffTime = deadlineDate - today;
        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
        return diffDays > 0 ? diffDays : 0;
    }

    updateStatistics(proposals) {
        const total = proposals.length;
        const approved = proposals.filter(p => p.status === 'Approved').length;
        const pending = proposals.filter(p => ['Draft', 'Submitted', 'Under Review'].includes(p.status)).length;
        const successRate = total > 0 ? Math.round((approved / total) * 100) : 0;

        document.getElementById('total-proposals').textContent = total;
        document.getElementById('approved-proposals').textContent = approved;
        document.getElementById('pending-proposals').textContent = pending;
        document.getElementById('success-rate').textContent = successRate + '%';
    }

    renderProposals(proposals) {
        const container = document.getElementById('proposals-list');
        
        if (proposals.length === 0) {
            container.innerHTML = '<p class="text-muted text-center py-4">No proposals found</p>';
            return;
        }

        const html = proposals.map(proposal => `
            <div class="proposal-item">
                <div class="row align-items-center">
                    <div class="col-md-4">
                        <div class="proposal-title">${proposal.title}</div>
                        <div class="proposal-meta">
                            <i class="fas fa-building me-1"></i> ${proposal.agency} • 
                            <i class="fas fa-tag me-1"></i> ${proposal.type}
                        </div>
                        ${this.renderDeadlineWarning(proposal)}
                    </div>
                    <div class="col-md-2">
                        <span class="badge status-${proposal.status.toLowerCase().replace(' ', '-')}">${proposal.status}</span>
                    </div>
                    <div class="col-md-2">
                        <span class="badge priority-${proposal.priority.toLowerCase()}">${proposal.priority}</span>
                    </div>
                    <div class="col-md-2">
                        <div class="proposal-amount">
                            ${this.formatCurrency(proposal.amount, proposal.currency)}
                        </div>
                    </div>
                    <div class="col-md-2">
                        <div class="btn-group">
                            <button class="btn btn-sm btn-outline-primary" onclick="proposalsManager.viewProposal(${proposal.id})">
                                <i class="fas fa-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-secondary" onclick="proposalsManager.editProposal(${proposal.id})">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-success" onclick="proposalsManager.submitProposal(${proposal.id})">
                                <i class="fas fa-paper-plane"></i>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    renderDeadlineWarning(proposal) {
        if (proposal.days_remaining <= 3) {
            return `
                <div class="deadline-warning ${proposal.days_remaining <= 1 ? 'deadline-urgent' : ''}">
                    <i class="fas fa-exclamation-triangle me-1"></i>
                    ${proposal.days_remaining <= 1 ? 'Deadline today!' : `${proposal.days_remaining} days remaining`}
                </div>
            `;
        }
        return '';
    }

    formatCurrency(amount, currency) {
        const currencySymbols = {
            'NGN (Naira)': '₦',
            'USD (US Dollar)': '$',
            'EUR (Euro)': '€',
            'GBP (British Pound)': '£'
        };
        
        const symbol = currencySymbols[currency] || currency;
        return `${symbol}${amount.toLocaleString()}`;
    }

    applyFilters() {
        let filteredProposals = this.proposals;

        // Apply search filter
        if (this.filters.search) {
            filteredProposals = filteredProposals.filter(proposal =>
                proposal.title.toLowerCase().includes(this.filters.search) ||
                proposal.agency.toLowerCase().includes(this.filters.search) ||
                proposal.type.toLowerCase().includes(this.filters.search)
            );
        }

        // Apply status filter
        if (this.filters.status) {
            filteredProposals = filteredProposals.filter(proposal =>
                proposal.status === this.filters.status
            );
        }

        // Apply priority filter
        if (this.filters.priority) {
            filteredProposals = filteredProposals.filter(proposal =>
                proposal.priority === this.filters.priority
            );
        }

        // Apply agency filter
        if (this.filters.agency) {
            filteredProposals = filteredProposals.filter(proposal =>
                proposal.agency === this.filters.agency
            );
        }

        this.renderProposals(filteredProposals);
    }

    clearFilters() {
        document.getElementById('search-proposals').value = '';
        document.getElementById('filter-status').value = '';
        document.getElementById('filter-priority').value = '';
        document.getElementById('filter-agency').value = '';
        
        this.filters = {
            search: '',
            status: '',
            priority: '',
            agency: ''
        };
        
        this.renderProposals(this.proposals);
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
    showNewProposalModal() {
        const modal = new bootstrap.Modal(document.getElementById('newProposalModal'));
        modal.show();
    }

    async saveProposal() {
        try {
            const formData = {
                agency: document.getElementById('proposal-agency').value,
                type: document.getElementById('proposal-type').value,
                title: document.getElementById('proposal-title').value,
                projectName: document.getElementById('project-name').value,
                description: document.getElementById('project-description').value,
                amount: parseFloat(document.getElementById('requested-amount').value),
                currency: document.getElementById('proposal-currency').value,
                duration: parseInt(document.getElementById('project-duration').value),
                submissionDate: document.getElementById('submission-date').value,
                deadline: document.getElementById('proposal-deadline').value,
                priority: document.getElementById('proposal-priority').value,
                manager: document.getElementById('project-manager').value
            };

            // Validate required fields
            if (!formData.agency || !formData.type || !formData.title || !formData.projectName || !formData.description) {
                this.showToast('Please fill in all required fields', 'error');
                return;
            }

            this.showToast('Saving proposal...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchSaveProposal(formData);
            
            bootstrap.Modal.getInstance(document.getElementById('newProposalModal')).hide();
            this.showToast('Proposal saved successfully!', 'success');
            
            // Reset form
            document.getElementById('newProposalForm').reset();
            this.setDefaultDates();
            
            // Reload proposals
            this.loadProposals();
            
        } catch (error) {
            console.error('Error saving proposal:', error);
            this.showToast('Error saving proposal', 'error');
        }
    }

    async fetchSaveProposal(formData) {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true, id: Date.now() });
            }, 1000);
        });
    }

    // Action functions
    viewProposal(id) {
        this.showToast(`Viewing proposal ${id}`, 'info');
    }

    editProposal(id) {
        this.showToast(`Editing proposal ${id}`, 'info');
    }

    async submitProposal(id) {
        try {
            this.showToast('Submitting proposal...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchSubmitProposal(id);
            
            this.showToast('Proposal submitted successfully!', 'success');
            this.loadProposals();
        } catch (error) {
            console.error('Error submitting proposal:', error);
            this.showToast('Error submitting proposal', 'error');
        }
    }

    async fetchSubmitProposal(id) {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true });
            }, 1000);
        });
    }

    logout() {
        localStorage.removeItem('auth_token');
        window.location.href = 'auth.html';
    }
}

// Initialize the proposals manager
const proposalsManager = new ProposalsManager();

// Global functions for HTML onclick events
function showNewProposalModal() {
    proposalsManager.showNewProposalModal();
}

function saveProposal() {
    proposalsManager.saveProposal();
}

function applyFilters() {
    proposalsManager.applyFilters();
}

function clearFilters() {
    proposalsManager.clearFilters();
}

function logout() {
    proposalsManager.logout();
}
