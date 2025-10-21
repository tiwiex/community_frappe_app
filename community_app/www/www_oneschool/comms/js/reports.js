// Reports and Analytics JavaScript
class ReportsManager {
    constructor() {
        this.charts = {};
        this.reportData = {};
        this.init();
    }

    init() {
        this.checkAuthentication();
        this.loadReportData();
        this.setupCharts();
    }

    checkAuthentication() {
        const token = localStorage.getItem('auth_token');
        if (!token) {
            window.location.href = 'auth.html';
        }
    }

    async loadReportData() {
        try {
            this.showLoading('top-agencies-list');
            
            // Simulate API call - replace with actual Frappe API
            const reportData = await this.fetchReportData();
            this.reportData = reportData;
            this.updateMetrics(reportData);
            this.renderTopAgencies(reportData.topAgencies);
        } catch (error) {
            console.error('Error loading report data:', error);
        }
    }

    async fetchReportData() {
        // Simulate API call - replace with actual Frappe API
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({
                    totalCommunications: 156,
                    responseRate: 78.5,
                    proposalSuccessRate: 65.2,
                    totalFunding: 45000000,
                    avgResponseTime: 3.2,
                    activeAgencies: 25,
                    pendingFollowups: 12,
                    overdueTasks: 5,
                    topAgencies: [
                        { name: 'UNESCO Nigeria', successRate: 85, communications: 25, proposals: 8 },
                        { name: 'UNICEF Nigeria', successRate: 78, communications: 22, proposals: 6 },
                        { name: 'World Bank Nigeria', successRate: 72, communications: 18, proposals: 5 },
                        { name: 'USAID Nigeria', successRate: 68, communications: 15, proposals: 4 },
                        { name: 'DFID Nigeria', successRate: 65, communications: 12, proposals: 3 }
                    ],
                    communicationTrends: {
                        labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                        datasets: [
                            { label: 'Initial Contact', data: [12, 15, 18, 14, 16, 20] },
                            { label: 'Follow-up', data: [8, 12, 15, 10, 14, 18] },
                            { label: 'Proposal Submission', data: [3, 5, 7, 4, 6, 8] }
                        ]
                    },
                    communicationStatus: {
                        labels: ['Sent', 'Delivered', 'Read', 'Replied', 'Closed'],
                        data: [25, 20, 35, 28, 12]
                    },
                    proposalSuccess: {
                        labels: ['UNESCO', 'UNICEF', 'World Bank', 'USAID', 'DFID'],
                        data: [85, 78, 72, 68, 65]
                    },
                    fundingTrends: {
                        labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                        data: [5000000, 7500000, 12000000, 8000000, 15000000, 18000000]
                    },
                    responseTimes: {
                        labels: ['UNESCO', 'UNICEF', 'World Bank', 'USAID', 'DFID'],
                        data: [2.1, 2.8, 3.5, 4.2, 3.9]
                    }
                });
            }, 1000);
        });
    }

    updateMetrics(data) {
        document.getElementById('total-communications').textContent = data.totalCommunications;
        document.getElementById('response-rate').textContent = data.responseRate + '%';
        document.getElementById('proposal-success').textContent = data.proposalSuccessRate + '%';
        document.getElementById('total-funding').textContent = '₦' + data.totalFunding.toLocaleString();
        document.getElementById('avg-response-time').textContent = data.avgResponseTime;
        document.getElementById('active-agencies').textContent = data.activeAgencies;
        document.getElementById('pending-followups').textContent = data.pendingFollowups;
        document.getElementById('overdue-tasks').textContent = data.overdueTasks;
    }

    renderTopAgencies(agencies) {
        const container = document.getElementById('top-agencies-list');
        
        const html = agencies.map((agency, index) => `
            <div class="d-flex justify-content-between align-items-center mb-3">
                <div>
                    <div class="fw-bold">${index + 1}. ${agency.name}</div>
                    <small class="text-muted">${agency.communications} communications, ${agency.proposals} proposals</small>
                </div>
                <div class="text-end">
                    <div class="fw-bold text-success">${agency.successRate}%</div>
                    <small class="text-muted">Success Rate</small>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    setupCharts() {
        // Wait for data to load before setting up charts
        setTimeout(() => {
            this.createCommunicationTrendsChart();
            this.createCommunicationStatusChart();
            this.createProposalSuccessChart();
            this.createFundingTrendsChart();
            this.createResponseTimeChart();
        }, 1500);
    }

    createCommunicationTrendsChart() {
        const ctx = document.getElementById('communicationTrendsChart').getContext('2d');
        const data = this.reportData.communicationTrends;
        
        this.charts.communicationTrends = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: data.datasets.map(dataset => ({
                    label: dataset.label,
                    data: dataset.data,
                    borderColor: this.getRandomColor(),
                    backgroundColor: this.getRandomColor(0.1),
                    tension: 0.4,
                    fill: false
                }))
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    createCommunicationStatusChart() {
        const ctx = document.getElementById('communicationStatusChart').getContext('2d');
        const data = this.reportData.communicationStatus;
        
        this.charts.communicationStatus = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.labels,
                datasets: [{
                    data: data.data,
                    backgroundColor: [
                        '#2c5aa0',
                        '#17a2b8',
                        '#28a745',
                        '#ffc107',
                        '#6c757d'
                    ],
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                    }
                }
            }
        });
    }

    createProposalSuccessChart() {
        const ctx = document.getElementById('proposalSuccessChart').getContext('2d');
        const data = this.reportData.proposalSuccess;
        
        this.charts.proposalSuccess = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Success Rate (%)',
                    data: data.data,
                    backgroundColor: '#28a745',
                    borderColor: '#1e7e34',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    }

    createFundingTrendsChart() {
        const ctx = document.getElementById('fundingTrendsChart').getContext('2d');
        const data = this.reportData.fundingTrends;
        
        this.charts.fundingTrends = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Funding Amount (₦)',
                    data: data.data,
                    borderColor: '#2c5aa0',
                    backgroundColor: 'rgba(44, 90, 160, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '₦' + (value / 1000000).toFixed(1) + 'M';
                            }
                        }
                    }
                }
            }
        });
    }

    createResponseTimeChart() {
        const ctx = document.getElementById('responseTimeChart').getContext('2d');
        const data = this.reportData.responseTimes;
        
        this.charts.responseTime = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Response Time (Days)',
                    data: data.data,
                    backgroundColor: '#ffc107',
                    borderColor: '#e0a800',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    getRandomColor(alpha = 1) {
        const colors = [
            '#2c5aa0',
            '#17a2b8',
            '#28a745',
            '#ffc107',
            '#dc3545',
            '#6f42c1',
            '#fd7e14',
            '#20c997'
        ];
        const color = colors[Math.floor(Math.random() * colors.length)];
        return alpha < 1 ? color + Math.floor(alpha * 255).toString(16).padStart(2, '0') : color;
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

    exportReport() {
        this.showToast('Exporting report...', 'info');
        
        // Simulate export process
        setTimeout(() => {
            this.showToast('Report exported successfully!', 'success');
        }, 2000);
    }

    refreshReports() {
        this.showToast('Refreshing reports...', 'info');
        this.loadReportData();
        
        // Refresh charts
        setTimeout(() => {
            Object.values(this.charts).forEach(chart => {
                if (chart) {
                    chart.update();
                }
            });
            this.showToast('Reports refreshed successfully!', 'success');
        }, 1000);
    }

    logout() {
        localStorage.removeItem('auth_token');
        window.location.href = 'auth.html';
    }
}

// Initialize the reports manager
const reportsManager = new ReportsManager();

// Global functions for HTML onclick events
function exportReport() {
    reportsManager.exportReport();
}

function refreshReports() {
    reportsManager.refreshReports();
}

function logout() {
    reportsManager.logout();
}

