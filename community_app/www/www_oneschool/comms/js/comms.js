// Communication Management System JavaScript
class CommunicationManager {
    constructor() {
        this.currentSection = 'dashboard';
        this.agencies = [];
        this.correspondences = [];
        this.proposals = [];
        this.dashboardData = {};
        this.init();
    }

    init() {
        this.checkAuthentication();
        this.loadDashboardData();
        this.setupEventListeners();
        this.loadAgencies();
    }

    checkAuthentication() {
        // Check if user is authenticated
        const token = localStorage.getItem('auth_token');
        if (!token) {
            this.showLoginModal();
        }
    }

    showLoginModal() {
        const loginHtml = `
            <div class="modal fade" id="loginModal" tabindex="-1" data-bs-backdrop="static" data-bs-keyboard="false">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">
                                <i class="fas fa-lock me-2"></i>
                                Authentication Required
                            </h5>
                        </div>
                        <div class="modal-body">
                            <form id="loginForm">
                                <div class="mb-3">
                                    <label class="form-label">Password</label>
                                    <input type="password" class="form-control" id="login-password" required>
                                    <div class="form-text">Enter the communication management password</div>
                                </div>
                            </form>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-primary" onclick="communicationManager.authenticate()">
                                <i class="fas fa-sign-in-alt me-2"></i>
                                Login
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', loginHtml);
        const loginModal = new bootstrap.Modal(document.getElementById('loginModal'));
        loginModal.show();
    }

    authenticate() {
        const password = document.getElementById('login-password').value;
        const correctPassword = 'OneSchool2024!'; // Change this to your desired password
        
        if (password === correctPassword) {
            localStorage.setItem('auth_token', 'authenticated');
            bootstrap.Modal.getInstance(document.getElementById('loginModal')).hide();
            this.showToast('Login successful!', 'success');
        } else {
            this.showToast('Invalid password!', 'error');
        }
    }

    logout() {
        localStorage.removeItem('auth_token');
        location.reload();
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
            this.filterCorrespondences();
        });
    }

    async loadDashboardData() {
        try {
            this.showLoading('dashboard-section');
            
            // Simulate API calls - replace with actual Frappe API calls
            const dashboardData = await this.fetchDashboardData();
            this.updateDashboard(dashboardData);
            
        } catch (error) {
            console.error('Error loading dashboard:', error);
            this.showToast('Error loading dashboard data', 'error');
        }
    }

    async fetchDashboardData() {
        try {
            // Get dashboard statistics
            const statsResponse = await fetch('/api/method/comms.api.get_dashboard_stats');
            const stats = await statsResponse.json();
            
            if (stats.error) {
                throw new Error(stats.error);
            }
            
            // Get recent correspondence
            const correspondenceResponse = await fetch('/api/method/comms.api.get_correspondence_list?limit=5');
            const correspondenceData = await correspondenceResponse.json();
            
            if (correspondenceData.error) {
                throw new Error(correspondenceData.error);
            }
            
            // Get recent proposals
            const proposalsResponse = await fetch('/api/method/comms.api.get_proposals_list?limit=5');
            const proposalsData = await proposalsResponse.json();
            
            if (proposalsData.error) {
                throw new Error(proposalsData.error);
            }
            
            return {
                totalAgencies: stats.totals.agencies,
                activeCorrespondences: stats.totals.correspondence,
                pendingFollowups: this.getPendingFollowups(stats.correspondence_stats),
                activeProposals: stats.totals.proposals,
                recentCommunications: correspondenceData.data || [],
                urgentActions: this.getUrgentActions(correspondenceData.data || [])
            };
        } catch (error) {
            console.error('Error fetching dashboard data:', error);
            // Return fallback data
            return {
                totalAgencies: 0,
                activeCorrespondences: 0,
                pendingFollowups: 0,
                activeProposals: 0,
                recentCommunications: [],
                urgentActions: []
            };
        }
    }
    
    getPendingFollowups(correspondenceStats) {
        if (!correspondenceStats) return 0;
        const pending = correspondenceStats.find(stat => stat.status === 'Draft' || stat.status === 'Sent');
        return pending ? pending.count : 0;
    }
    
    getUrgentActions(communications) {
        return communications.filter(comm => 
            comm.priority === 'Urgent' || comm.priority === 'High'
        ).slice(0, 3);
    }

    updateDashboard(data) {
        document.getElementById('total-agencies').textContent = data.totalAgencies;
        document.getElementById('active-correspondences').textContent = data.activeCorrespondences;
        document.getElementById('pending-followups').textContent = data.pendingFollowups;
        document.getElementById('active-proposals').textContent = data.activeProposals;

        this.renderRecentCommunications(data.recentCommunications);
        this.renderUrgentActions(data.urgentActions);
    }

    renderRecentCommunications(communications) {
        const container = document.getElementById('recent-communications');
        if (communications.length === 0) {
            container.innerHTML = '<p class="text-muted">No recent communications</p>';
            return;
        }

        const html = communications.map(comm => `
            <div class="correspondence-item">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <h6 class="mb-1">${comm.subject || 'No Subject'}</h6>
                        <p class="text-muted mb-1">${comm.donor_agency || 'Unknown Agency'} • ${comm.correspondence_type || 'Unknown Type'}</p>
                        <small class="text-muted">${this.formatDate(comm.created)}</small>
                    </div>
                    <div class="text-end">
                        <span class="badge status-${(comm.status || 'Draft').toLowerCase()}">${comm.status || 'Draft'}</span>
                        <span class="badge priority-${(comm.priority || 'Medium').toLowerCase()}">${comm.priority || 'Medium'}</span>
                    </div>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }
    
    formatDate(dateString) {
        if (!dateString) return 'Unknown Date';
        const date = new Date(dateString);
        return date.toLocaleDateString();
    }

    renderUrgentActions(actions) {
        const container = document.getElementById('urgent-actions');
        if (actions.length === 0) {
            container.innerHTML = '<p class="text-muted">No urgent actions</p>';
            return;
        }

        const html = actions.map(action => `
            <div class="alert alert-warning">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <strong>${action.subject || 'No Subject'}</strong>
                        <br>
                        <small>${action.donor_agency || 'Unknown Agency'} • Created: ${this.formatDate(action.created)}</small>
                    </div>
                    <span class="badge priority-${(action.priority || 'Medium').toLowerCase()}">${action.priority || 'Medium'}</span>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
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
        try {
            const response = await fetch('/api/method/comms.api.get_agencies_list?limit=100');
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            return data.data || [];
        } catch (error) {
            console.error('Error fetching agencies:', error);
            // Return fallback data
            return [
                { name: 'UNESCO Nigeria', agency_name: 'UNESCO Nigeria', contact_person: 'Dr. Ydo Yao', email: 'y.yao@unesco.org' },
                { name: 'UNICEF Nigeria', agency_name: 'UNICEF Nigeria', contact_person: 'Peter Hawkins', email: 'peter.hawkins@unicef.org' },
                { name: 'World Bank Nigeria', agency_name: 'World Bank Nigeria', contact_person: 'Shubham Chaudhuri', email: 'schaudhuri@worldbank.org' }
            ];
        }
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

    showSection(sectionName) {
        // Hide all sections
        const sections = ['dashboard-section', 'correspondence-section', 'proposals-section', 'agencies-section', 'workflow-section', 'reports-section'];
        sections.forEach(section => {
            document.getElementById(section).style.display = 'none';
        });

        // Show selected section
        document.getElementById(sectionName + '-section').style.display = 'block';

        // Update navigation
        document.querySelectorAll('.sidebar .nav-link').forEach(link => {
            link.classList.remove('active');
        });
        event.target.classList.add('active');

        // Load section data
        this.loadSectionData(sectionName);
    }

    loadSectionData(sectionName) {
        switch (sectionName) {
            case 'correspondence':
                this.loadCorrespondences();
                break;
            case 'proposals':
                this.loadProposals();
                break;
            case 'agencies':
                this.loadAgenciesList();
                break;
            case 'workflow':
                // Workflow section doesn't need additional data loading
                break;
            case 'reports':
                this.loadReports();
                break;
        }
    }

    async loadCorrespondences() {
        try {
            this.showLoading('correspondence-list');
            
            // Simulate API call - replace with actual Frappe API
            const correspondences = await this.fetchCorrespondences();
            this.renderCorrespondences(correspondences);
        } catch (error) {
            console.error('Error loading correspondences:', error);
        }
    }

    async fetchCorrespondences() {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve([
                    {
                        id: 1,
                        agency: 'UNESCO Nigeria',
                        subject: 'Partnership Discussion',
                        type: 'Initial Contact',
                        status: 'Replied',
                        priority: 'High',
                        date: '2024-12-19',
                        assigned: 'Administrator'
                    },
                    {
                        id: 2,
                        agency: 'UNICEF Nigeria',
                        subject: 'Follow-up on Proposal',
                        type: 'Follow-up',
                        status: 'Sent',
                        priority: 'Medium',
                        date: '2024-12-18',
                        assigned: 'Administrator'
                    }
                ]);
            }, 1000);
        });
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
                    <div class="col-md-3">
                        <h6 class="mb-1">${comm.subject}</h6>
                        <p class="text-muted mb-0">${comm.agency}</p>
                    </div>
                    <div class="col-md-2">
                        <span class="badge bg-secondary">${comm.type}</span>
                    </div>
                    <div class="col-md-2">
                        <span class="badge status-${comm.status.toLowerCase()}">${comm.status}</span>
                    </div>
                    <div class="col-md-2">
                        <span class="badge priority-${comm.priority.toLowerCase()}">${comm.priority}</span>
                    </div>
                    <div class="col-md-2">
                        <small class="text-muted">${comm.date}</small>
                    </div>
                    <div class="col-md-1">
                        <div class="btn-group">
                            <button class="btn btn-sm btn-outline-primary" onclick="communicationManager.viewCorrespondence(${comm.id})">
                                <i class="fas fa-eye"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-secondary" onclick="communicationManager.editCorrespondence(${comm.id})">
                                <i class="fas fa-edit"></i>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    filterCorrespondences() {
        const searchTerm = document.getElementById('search-correspondence').value.toLowerCase();
        const statusFilter = document.getElementById('filter-status').value;
        const priorityFilter = document.getElementById('filter-priority').value;
        const typeFilter = document.getElementById('filter-type').value;

        // Apply filters to correspondences
        // This would filter the existing correspondences array
        console.log('Filtering correspondences:', { searchTerm, statusFilter, priorityFilter, typeFilter });
    }

    applyFilters() {
        this.filterCorrespondences();
    }

    clearFilters() {
        document.getElementById('search-correspondence').value = '';
        document.getElementById('filter-status').value = '';
        document.getElementById('filter-priority').value = '';
        document.getElementById('filter-type').value = '';
        this.filterCorrespondences();
    }

    async loadAgenciesList() {
        try {
            this.showLoading('agencies-list');
            
            const agencies = this.agencies;
            this.renderAgenciesList(agencies);
        } catch (error) {
            console.error('Error loading agencies list:', error);
        }
    }

    renderAgenciesList(agencies) {
        const container = document.getElementById('agencies-list');
        
        if (agencies.length === 0) {
            container.innerHTML = '<p class="text-muted text-center py-4">No agencies found</p>';
            return;
        }

        const html = agencies.map(agency => `
            <div class="agency-card">
                <div class="agency-name">${agency.agency_name}</div>
                <div class="agency-type">International NGO</div>
                <div class="contact-info">
                    <i class="fas fa-user me-1"></i> ${agency.contact_person}<br>
                    <i class="fas fa-envelope me-1"></i> ${agency.email}
                </div>
                <div class="action-buttons">
                    <button class="btn btn-sm btn-primary" onclick="communicationManager.viewAgencyDashboard('${agency.name}')">
                        <i class="fas fa-tachometer-alt me-1"></i> Dashboard
                    </button>
                    <button class="btn btn-sm btn-outline-primary" onclick="communicationManager.newCommunication('${agency.name}')">
                        <i class="fas fa-envelope me-1"></i> New Communication
                    </button>
                    <button class="btn btn-sm btn-outline-success" onclick="communicationManager.newProposal('${agency.name}')">
                        <i class="fas fa-file-alt me-1"></i> New Proposal
                    </button>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    viewAgencyDashboard(agencyName) {
        const agency = this.agencies.find(a => a.name === agencyName);
        if (!agency) return;

        // Show agency dashboard modal
        const modal = new bootstrap.Modal(document.getElementById('agencyDashboardModal'));
        document.getElementById('agency-dashboard-content').innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <h5>Agency Information</h5>
                    <p><strong>Name:</strong> ${agency.agency_name}</p>
                    <p><strong>Contact:</strong> ${agency.contact_person}</p>
                    <p><strong>Email:</strong> ${agency.email}</p>
                </div>
                <div class="col-md-6">
                    <h5>Recent Activity</h5>
                    <p class="text-muted">Loading activity...</p>
                </div>
            </div>
            <div class="row mt-4">
                <div class="col-12">
                    <h5>Quick Actions</h5>
                    <button class="btn btn-primary me-2" onclick="communicationManager.newCommunication('${agencyName}')">
                        <i class="fas fa-envelope me-1"></i> New Communication
                    </button>
                    <button class="btn btn-success me-2" onclick="communicationManager.newProposal('${agencyName}')">
                        <i class="fas fa-file-alt me-1"></i> New Proposal
                    </button>
                    <button class="btn btn-info" onclick="communicationManager.createInitialContactWorkflow('${agencyName}')">
                        <i class="fas fa-handshake me-1"></i> Initial Contact Workflow
                    </button>
                </div>
            </div>
        `;
        modal.show();
    }

    newCommunication(agencyName = null) {
        if (agencyName) {
            document.getElementById('correspondence-agency').value = agencyName;
        }
        const modal = new bootstrap.Modal(document.getElementById('newCorrespondenceModal'));
        modal.show();
    }

    newProposal(agencyName = null) {
        this.showToast('New proposal functionality coming soon!', 'info');
    }

    async createInitialContactWorkflow(agencyName) {
        try {
            this.showToast('Creating initial contact workflow...', 'info');
            
            // Simulate API call - replace with actual Frappe API
            await this.fetchCreateInitialContactWorkflow(agencyName);
            
            this.showToast('Initial contact workflow created successfully!', 'success');
        } catch (error) {
            console.error('Error creating workflow:', error);
            this.showToast('Error creating workflow', 'error');
        }
    }

    async fetchCreateInitialContactWorkflow(agencyName) {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true });
            }, 1000);
        });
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
            
            // Reload correspondences if on correspondence page
            if (this.currentSection === 'correspondence') {
                this.loadCorrespondences();
            }
            
        } catch (error) {
            console.error('Error saving correspondence:', error);
            this.showToast('Error saving communication', 'error');
        }
    }

    async fetchSaveCorrespondence(formData) {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ success: true, id: Date.now() });
            }, 1000);
        });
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

    // Navigation functions - now handled by direct links to separate pages

    // Modal functions
    showNewCorrespondenceModal() {
        const modal = new bootstrap.Modal(document.getElementById('newCorrespondenceModal'));
        modal.show();
    }

    showNewProposalModal() {
        this.showToast('New proposal functionality coming soon!', 'info');
    }

    showNewAgencyModal() {
        this.showToast('New agency functionality coming soon!', 'info');
    }

    showInitialContactModal() {
        this.showToast('Initial contact workflow functionality coming soon!', 'info');
    }

    showFollowUpModal() {
        this.showToast('Follow-up workflow functionality coming soon!', 'info');
    }

    showProposalWorkflowModal() {
        this.showToast('Proposal workflow functionality coming soon!', 'info');
    }

    // Placeholder functions for future implementation
    loadProposals() {
        this.showLoading('proposals-list');
        setTimeout(() => {
            document.getElementById('proposals-list').innerHTML = '<p class="text-muted text-center py-4">Proposals functionality coming soon!</p>';
        }, 1000);
    }

    loadReports() {
        document.getElementById('communication-summary').innerHTML = '<p class="text-muted">Reports functionality coming soon!</p>';
        document.getElementById('proposal-analytics').innerHTML = '<p class="text-muted">Analytics functionality coming soon!</p>';
    }

    viewCorrespondence(id) {
        this.showToast(`Viewing correspondence ${id}`, 'info');
    }

    editCorrespondence(id) {
        this.showToast(`Editing correspondence ${id}`, 'info');
    }
}

// Initialize the communication manager
const communicationManager = new CommunicationManager();

// Global functions for HTML onclick events
// Navigation is now handled by direct links to separate pages

function showNewCorrespondenceModal() {
    communicationManager.showNewCorrespondenceModal();
}

function showNewProposalModal() {
    communicationManager.showNewProposalModal();
}

function showNewAgencyModal() {
    communicationManager.showNewAgencyModal();
}

function showInitialContactModal() {
    communicationManager.showInitialContactModal();
}

function showFollowUpModal() {
    communicationManager.showFollowUpModal();
}

function showProposalWorkflowModal() {
    communicationManager.showProposalWorkflowModal();
}

function applyFilters() {
    communicationManager.applyFilters();
}

function clearFilters() {
    communicationManager.clearFilters();
}

function saveCorrespondence() {
    communicationManager.saveCorrespondence();
}

function logout() {
    communicationManager.logout();
}
