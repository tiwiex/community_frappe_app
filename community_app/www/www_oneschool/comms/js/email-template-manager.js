// Email Template Manager JavaScript
class EmailTemplateManager {
    constructor() {
        this.currentFilter = 'all';
        this.init();
    }

    init() {
        this.loadTemplates();
        this.setupEventListeners();
    }

    setupEventListeners() {
        // Template form submission
        document.getElementById('newTemplateForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.saveTemplate();
        });
    }

    loadTemplates() {
        const templates = emailTemplates.getAllTemplates();
        this.renderTemplates(templates);
    }

    renderTemplates(templates) {
        const container = document.getElementById('templates-grid');
        
        if (templates.length === 0) {
            container.innerHTML = `
                <div class="col-12">
                    <div class="text-center py-5">
                        <i class="fas fa-envelope-open-text fa-3x text-muted mb-3"></i>
                        <h5 class="text-muted">No email templates found</h5>
                        <p class="text-muted">Create your first email template to get started</p>
                        <button class="btn btn-primary" onclick="showNewTemplateModal()">
                            <i class="fas fa-plus me-2"></i>
                            Create Template
                        </button>
                    </div>
                </div>
            `;
            return;
        }

        const html = templates.map(template => `
            <div class="col-md-6 col-lg-4 mb-4">
                <div class="card template-card h-100" onclick="templateManager.previewTemplate('${template.id}')">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <h6 class="mb-0">${template.name}</h6>
                        <div class="dropdown">
                            <button class="btn btn-sm btn-outline-secondary dropdown-toggle" type="button" data-bs-toggle="dropdown" onclick="event.stopPropagation()">
                                <i class="fas fa-ellipsis-v"></i>
                            </button>
                            <ul class="dropdown-menu">
                                <li><a class="dropdown-item" href="#" onclick="templateManager.previewTemplate('${template.id}')">
                                    <i class="fas fa-eye me-2"></i>Preview
                                </a></li>
                                <li><a class="dropdown-item" href="#" onclick="templateManager.editTemplate('${template.id}')">
                                    <i class="fas fa-edit me-2"></i>Edit
                                </a></li>
                                <li><a class="dropdown-item" href="#" onclick="templateManager.duplicateTemplate('${template.id}')">
                                    <i class="fas fa-copy me-2"></i>Duplicate
                                </a></li>
                                <li><hr class="dropdown-divider"></li>
                                <li><a class="dropdown-item text-danger" href="#" onclick="templateManager.deleteTemplate('${template.id}')">
                                    <i class="fas fa-trash me-2"></i>Delete
                                </a></li>
                            </ul>
                        </div>
                    </div>
                    <div class="card-body">
                        <div class="template-preview">
                            <h6 class="text-muted">Subject:</h6>
                            <p class="small">${template.subject}</p>
                            <h6 class="text-muted">Body Preview:</h6>
                            <p class="small text-muted">${template.body.substring(0, 150)}...</p>
                        </div>
                    </div>
                    <div class="card-footer">
                        <div class="d-flex justify-content-between">
                            <small class="text-muted">
                                <i class="fas fa-tag me-1"></i>
                                ${this.getTemplateCategory(template.id)}
                            </small>
                            <button class="btn btn-sm btn-primary" onclick="event.stopPropagation(); templateManager.useTemplate('${template.id}')">
                                <i class="fas fa-envelope me-1"></i>
                                Use
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');

        container.innerHTML = html;
    }

    getTemplateCategory(templateId) {
        const categories = {
            'initial_contact': 'Correspondence',
            'follow_up': 'Correspondence',
            'proposal_submission': 'Proposals',
            'meeting_request': 'Meetings',
            'thank_you': 'Correspondence',
            'reminder': 'Correspondence',
            'infrastructure_proposal': 'Proposals'
        };
        return categories[templateId] || 'General';
    }

    filterTemplates(category) {
        this.currentFilter = category;
        
        // Update active button
        document.querySelectorAll('.btn-group .btn').forEach(btn => {
            btn.classList.remove('active');
        });
        event.target.classList.add('active');
        
        // Filter templates
        const templates = emailTemplates.getAllTemplates();
        let filteredTemplates = templates;
        
        if (category !== 'all') {
            filteredTemplates = templates.filter(template => {
                const templateCategory = this.getTemplateCategory(template.id).toLowerCase();
                return templateCategory === category.toLowerCase();
            });
        }
        
        this.renderTemplates(filteredTemplates);
    }

    previewTemplate(templateId) {
        const template = emailTemplates.getTemplate(templateId);
        if (!template) return;
        
        // Show preview modal
        document.getElementById('preview-subject').textContent = template.subject;
        document.getElementById('preview-body').textContent = template.body;
        
        const modal = new bootstrap.Modal(document.getElementById('templatePreviewModal'));
        modal.show();
        
        // Store current template ID for use
        this.currentTemplateId = templateId;
    }

    useTemplate(templateId) {
        const template = emailTemplates.getTemplate(templateId);
        if (!template) return;
        
        // Redirect to correspondence page with template pre-filled
        const params = new URLSearchParams({
            template: templateId,
            subject: template.subject,
            body: template.body
        });
        
        window.location.href = `/comms/correspondence.html?${params.toString()}`;
    }

    editTemplate(templateId) {
        const template = emailTemplates.getTemplate(templateId);
        if (!template) return;
        
        // Pre-fill the form
        document.getElementById('template-name').value = template.name;
        document.getElementById('template-subject').value = template.subject;
        document.getElementById('template-body').value = template.body;
        
        // Show edit modal
        const modal = new bootstrap.Modal(document.getElementById('newTemplateModal'));
        modal.show();
        
        // Store template ID for update
        this.editingTemplateId = templateId;
    }

    duplicateTemplate(templateId) {
        const template = emailTemplates.getTemplate(templateId);
        if (!template) return;
        
        // Pre-fill the form with duplicated content
        document.getElementById('template-name').value = `${template.name} (Copy)`;
        document.getElementById('template-subject').value = template.subject;
        document.getElementById('template-body').value = template.body;
        
        // Show new template modal
        const modal = new bootstrap.Modal(document.getElementById('newTemplateModal'));
        modal.show();
        
        // Clear editing template ID
        this.editingTemplateId = null;
    }

    deleteTemplate(templateId) {
        if (confirm('Are you sure you want to delete this template?')) {
            if (emailTemplates.deleteTemplate(templateId)) {
                this.showToast('Template deleted successfully', 'success');
                this.loadTemplates();
            } else {
                this.showToast('Error deleting template', 'error');
            }
        }
    }

    saveTemplate() {
        const name = document.getElementById('template-name').value;
        const subject = document.getElementById('template-subject').value;
        const body = document.getElementById('template-body').value;
        
        if (!name || !subject || !body) {
            this.showToast('Please fill in all fields', 'error');
            return;
        }
        
        try {
            if (this.editingTemplateId) {
                // Update existing template
                emailTemplates.updateTemplate(this.editingTemplateId, name, subject, body);
                this.showToast('Template updated successfully', 'success');
            } else {
                // Create new template
                emailTemplates.createCustomTemplate(name, subject, body);
                this.showToast('Template created successfully', 'success');
            }
            
            // Close modal and reload templates
            const modal = bootstrap.Modal.getInstance(document.getElementById('newTemplateModal'));
            modal.hide();
            
            // Reset form
            document.getElementById('newTemplateForm').reset();
            this.editingTemplateId = null;
            
            this.loadTemplates();
            
        } catch (error) {
            this.showToast('Error saving template: ' + error.message, 'error');
        }
    }

    showNewTemplateModal() {
        // Reset form
        document.getElementById('newTemplateForm').reset();
        this.editingTemplateId = null;
        
        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('newTemplateModal'));
        modal.show();
    }

    showToast(message, type = 'info') {
        // Create toast element
        const toastHtml = `
            <div class="toast align-items-center text-white bg-${type === 'error' ? 'danger' : type === 'success' ? 'success' : 'info'} border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        // Add to page
        let toastContainer = document.getElementById('toast-container');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.id = 'toast-container';
            toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
            document.body.appendChild(toastContainer);
        }
        
        toastContainer.insertAdjacentHTML('beforeend', toastHtml);
        
        // Show toast
        const toastElement = toastContainer.lastElementChild;
        const toast = new bootstrap.Toast(toastElement);
        toast.show();
        
        // Remove toast after it's hidden
        toastElement.addEventListener('hidden.bs.toast', () => {
            toastElement.remove();
        });
    }
}

// Initialize template manager
const templateManager = new EmailTemplateManager();

// Global functions for HTML onclick events
function showNewTemplateModal() {
    templateManager.showNewTemplateModal();
}

function filterTemplates(category) {
    templateManager.filterTemplates(category);
}
