# CareDecision Pro - Technical Specifications
## Phase 2: Core Features Development

### Document Information
- **Version**: 1.0
- **Date**: January 2025
- **Phase**: 2 - Core Features Development
- **Status**: Planning

---

## 🏗️ **System Architecture Overview**

### **Current Architecture**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Database      │
│   (Frappe)      │◄──►│   (Frappe)      │◄──►│   (MariaDB)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Assessment    │    │   ML Engine     │    │   User Data     │
│   System        │    │   (Python)      │    │   Storage       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### **Target Architecture (Phase 2)**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Database      │
│   (Frappe)      │◄──►│   (Frappe)      │◄──►│   (MariaDB)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   New Features  │    │   Enhanced      │    │   Expanded      │
│   - Legal Docs  │    │   ML Engine     │    │   Schema        │
│   - Care Mgmt   │    │   - New Models  │    │   - New Tables  │
│   - Family Com  │    │   - APIs        │    │   - Relations   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 📋 **Database Schema Design**

### **New Tables Required**

#### **1. Legal Documents Table**
```sql
CREATE TABLE `tabLegalDocument` (
    `name` varchar(140) PRIMARY KEY,
    `creation` datetime(6),
    `modified` datetime(6),
    `modified_by` varchar(140),
    `owner` varchar(140),
    `docstatus` int(1) DEFAULT 0,
    `parent` varchar(140),
    `parentfield` varchar(140),
    `parenttype` varchar(140),
    `idx` int(8),
    `document_type` varchar(140),
    `state` varchar(140),
    `user_id` varchar(140),
    `patient_name` varchar(140),
    `content` longtext,
    `status` varchar(140) DEFAULT 'Draft',
    `legal_expert_id` varchar(140),
    `review_date` datetime(6),
    `compliance_status` varchar(140),
    `pdf_url` varchar(500),
    `version` int(11) DEFAULT 1
);
```

#### **2. Care Management Table**
```sql
CREATE TABLE `tabCareManagement` (
    `name` varchar(140) PRIMARY KEY,
    `creation` datetime(6),
    `modified` datetime(6),
    `modified_by` varchar(140),
    `owner` varchar(140),
    `docstatus` int(1) DEFAULT 0,
    `parent` varchar(140),
    `parentfield` varchar(140),
    `parenttype` varchar(140),
    `idx` int(8),
    `patient_id` varchar(140),
    `care_coordinator_id` varchar(140),
    `start_date` date,
    `end_date` date,
    `status` varchar(140) DEFAULT 'Active',
    `care_level` varchar(140),
    `notes` longtext,
    `emergency_contact` varchar(140),
    `insurance_info` longtext
);
```

#### **3. Medication Tracking Table**
```sql
CREATE TABLE `tabMedication` (
    `name` varchar(140) PRIMARY KEY,
    `creation` datetime(6),
    `modified` datetime(6),
    `modified_by` varchar(140),
    `owner` varchar(140),
    `docstatus` int(1) DEFAULT 0,
    `parent` varchar(140),
    `parentfield` varchar(140),
    `parenttype` varchar(140),
    `idx` int(8),
    `patient_id` varchar(140),
    `medication_name` varchar(140),
    `dosage` varchar(140),
    `frequency` varchar(140),
    `start_date` date,
    `end_date` date,
    `prescribed_by` varchar(140),
    `pharmacy` varchar(140),
    `refill_date` date,
    `status` varchar(140) DEFAULT 'Active',
    `notes` longtext
);
```

#### **4. Family Communication Table**
```sql
CREATE TABLE `tabFamilyCommunication` (
    `name` varchar(140) PRIMARY KEY,
    `creation` datetime(6),
    `modified` datetime(6),
    `modified_by` varchar(140),
    `owner` varchar(140),
    `docstatus` int(1) DEFAULT 0,
    `parent` varchar(140),
    `parentfield` varchar(140),
    `parenttype` varchar(140),
    `idx` int(8),
    `family_id` varchar(140),
    `message_type` varchar(140),
    `subject` varchar(140),
    `content` longtext,
    `sender_id` varchar(140),
    `recipients` longtext,
    `priority` varchar(140) DEFAULT 'Normal',
    `status` varchar(140) DEFAULT 'Unread',
    `read_by` longtext,
    `attachments` longtext
);
```

#### **5. Appointment Management Table**
```sql
CREATE TABLE `tabAppointment` (
    `name` varchar(140) PRIMARY KEY,
    `creation` datetime(6),
    `modified` datetime(6),
    `modified_by` varchar(140),
    `owner` varchar(140),
    `docstatus` int(1) DEFAULT 0,
    `parent` varchar(140),
    `parentfield` varchar(140),
    `parenttype` varchar(140),
    `idx` int(8),
    `patient_id` varchar(140),
    `provider_id` varchar(140),
    `appointment_date` datetime(6),
    `duration` int(11),
    `appointment_type` varchar(140),
    `status` varchar(140) DEFAULT 'Scheduled',
    `notes` longtext,
    `location` varchar(140),
    `reminder_sent` int(1) DEFAULT 0,
    `cancellation_reason` varchar(140)
);
```

---

## 🔧 **API Endpoints Design**

### **Legal Document APIs**

#### **1. Create Legal Document**
```python
@frappe.whitelist()
def create_legal_document(document_type, state, patient_name, user_id):
    """
    Create a new legal document
    
    Args:
        document_type (str): Type of document (POA, Living Will, etc.)
        state (str): State for state-specific requirements
        patient_name (str): Name of the patient
        user_id (str): ID of the user creating the document
    
    Returns:
        dict: Document creation result
    """
    try:
        # Validate inputs
        if not all([document_type, state, patient_name, user_id]):
            return {"success": False, "message": "Missing required fields"}
        
        # Create document
        doc = frappe.new_doc("LegalDocument")
        doc.document_type = document_type
        doc.state = state
        doc.patient_name = patient_name
        doc.user_id = user_id
        doc.content = get_document_template(document_type, state)
        doc.insert()
        
        return {
            "success": True,
            "document_id": doc.name,
            "message": "Document created successfully"
        }
    except Exception as e:
        return {"success": False, "message": str(e)}
```

#### **2. Update Legal Document**
```python
@frappe.whitelist()
def update_legal_document(document_id, content, status="Draft"):
    """
    Update an existing legal document
    
    Args:
        document_id (str): ID of the document to update
        content (str): Updated document content
        status (str): Document status
    
    Returns:
        dict: Update result
    """
    try:
        doc = frappe.get_doc("LegalDocument", document_id)
        doc.content = content
        doc.status = status
        doc.save()
        
        return {
            "success": True,
            "message": "Document updated successfully"
        }
    except Exception as e:
        return {"success": False, "message": str(e)}
```

#### **3. Generate PDF**
```python
@frappe.whitelist()
def generate_pdf(document_id):
    """
    Generate PDF for a legal document
    
    Args:
        document_id (str): ID of the document
    
    Returns:
        dict: PDF generation result with URL
    """
    try:
        doc = frappe.get_doc("LegalDocument", document_id)
        
        # Generate PDF using Frappe's PDF generation
        pdf_content = frappe.get_print("LegalDocument", document_id)
        
        # Save PDF to file system
        file_path = f"/files/legal_documents/{document_id}.pdf"
        with open(file_path, "wb") as f:
            f.write(pdf_content)
        
        # Update document with PDF URL
        doc.pdf_url = file_path
        doc.save()
        
        return {
            "success": True,
            "pdf_url": file_path,
            "message": "PDF generated successfully"
        }
    except Exception as e:
        return {"success": False, "message": str(e)}
```

### **Care Management APIs**

#### **1. Create Care Plan**
```python
@frappe.whitelist()
def create_care_plan(patient_id, care_coordinator_id, care_level, start_date):
    """
    Create a new care management plan
    
    Args:
        patient_id (str): ID of the patient
        care_coordinator_id (str): ID of the care coordinator
        care_level (str): Level of care required
        start_date (str): Start date of care plan
    
    Returns:
        dict: Care plan creation result
    """
    try:
        doc = frappe.new_doc("CareManagement")
        doc.patient_id = patient_id
        doc.care_coordinator_id = care_coordinator_id
        doc.care_level = care_level
        doc.start_date = start_date
        doc.insert()
        
        return {
            "success": True,
            "care_plan_id": doc.name,
            "message": "Care plan created successfully"
        }
    except Exception as e:
        return {"success": False, "message": str(e)}
```

#### **2. Add Medication**
```python
@frappe.whitelist()
def add_medication(patient_id, medication_name, dosage, frequency, start_date):
    """
    Add a new medication to patient's care plan
    
    Args:
        patient_id (str): ID of the patient
        medication_name (str): Name of the medication
        dosage (str): Dosage information
        frequency (str): Frequency of administration
        start_date (str): Start date for medication
    
    Returns:
        dict: Medication addition result
    """
    try:
        doc = frappe.new_doc("Medication")
        doc.patient_id = patient_id
        doc.medication_name = medication_name
        doc.dosage = dosage
        doc.frequency = frequency
        doc.start_date = start_date
        doc.insert()
        
        return {
            "success": True,
            "medication_id": doc.name,
            "message": "Medication added successfully"
        }
    except Exception as e:
        return {"success": False, "message": str(e)}
```

### **Family Communication APIs**

#### **1. Send Family Message**
```python
@frappe.whitelist()
def send_family_message(family_id, message_type, subject, content, sender_id, recipients):
    """
    Send a message to family members
    
    Args:
        family_id (str): ID of the family group
        message_type (str): Type of message (Update, Alert, etc.)
        subject (str): Message subject
        content (str): Message content
        sender_id (str): ID of the sender
        recipients (list): List of recipient IDs
    
    Returns:
        dict: Message sending result
    """
    try:
        doc = frappe.new_doc("FamilyCommunication")
        doc.family_id = family_id
        doc.message_type = message_type
        doc.subject = subject
        doc.content = content
        doc.sender_id = sender_id
        doc.recipients = json.dumps(recipients)
        doc.insert()
        
        # Send notifications to recipients
        for recipient_id in recipients:
            send_notification(recipient_id, subject, content)
        
        return {
            "success": True,
            "message_id": doc.name,
            "message": "Message sent successfully"
        }
    except Exception as e:
        return {"success": False, "message": str(e)}
```

---

## 🎨 **Frontend Component Design**

### **Legal Document Generator Component**

#### **Component Structure**
```javascript
// LegalDocumentGenerator.js
class LegalDocumentGenerator extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            documentType: '',
            state: '',
            patientName: '',
            content: '',
            status: 'Draft',
            loading: false,
            error: null
        };
    }

    // Document type selection
    handleDocumentTypeChange = (type) => {
        this.setState({ documentType: type });
        this.loadTemplate(type, this.state.state);
    };

    // State selection
    handleStateChange = (state) => {
        this.setState({ state: state });
        this.loadTemplate(this.state.documentType, state);
    };

    // Load document template
    loadTemplate = async (documentType, state) => {
        try {
            this.setState({ loading: true });
            const response = await fetch('/api/method/care_placement.legal.get_template', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    document_type: documentType,
                    state: state
                })
            });
            
            const result = await response.json();
            if (result.success) {
                this.setState({ content: result.template });
            }
        } catch (error) {
            this.setState({ error: 'Failed to load template' });
        } finally {
            this.setState({ loading: false });
        }
    };

    // Save document
    saveDocument = async () => {
        try {
            this.setState({ loading: true });
            const response = await fetch('/api/method/care_placement.legal.create_document', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    document_type: this.state.documentType,
                    state: this.state.state,
                    patient_name: this.state.patientName,
                    content: this.state.content,
                    user_id: this.props.userId
                })
            });
            
            const result = await response.json();
            if (result.success) {
                this.props.onDocumentCreated(result.document_id);
            }
        } catch (error) {
            this.setState({ error: 'Failed to save document' });
        } finally {
            this.setState({ loading: false });
        }
    };

    render() {
        return (
            <div className="legal-document-generator">
                <div className="document-form">
                    <h2>Create Legal Document</h2>
                    
                    <div className="form-group">
                        <label>Document Type</label>
                        <select 
                            value={this.state.documentType}
                            onChange={(e) => this.handleDocumentTypeChange(e.target.value)}
                        >
                            <option value="">Select Document Type</option>
                            <option value="POA">Power of Attorney</option>
                            <option value="LivingWill">Living Will</option>
                            <option value="HealthcareProxy">Healthcare Proxy</option>
                        </select>
                    </div>

                    <div className="form-group">
                        <label>State</label>
                        <select 
                            value={this.state.state}
                            onChange={(e) => this.handleStateChange(e.target.value)}
                        >
                            <option value="">Select State</option>
                            <option value="CA">California</option>
                            <option value="NY">New York</option>
                            <option value="TX">Texas</option>
                            {/* Add all states */}
                        </select>
                    </div>

                    <div className="form-group">
                        <label>Patient Name</label>
                        <input 
                            type="text"
                            value={this.state.patientName}
                            onChange={(e) => this.setState({ patientName: e.target.value })}
                            placeholder="Enter patient name"
                        />
                    </div>

                    <div className="form-group">
                        <label>Document Content</label>
                        <textarea
                            value={this.state.content}
                            onChange={(e) => this.setState({ content: e.target.value })}
                            rows={20}
                            placeholder="Document content will be loaded here..."
                        />
                    </div>

                    <div className="form-actions">
                        <button 
                            onClick={this.saveDocument}
                            disabled={this.state.loading}
                            className="btn btn-primary"
                        >
                            {this.state.loading ? 'Saving...' : 'Save Document'}
                        </button>
                        
                        <button 
                            onClick={this.generatePDF}
                            disabled={this.state.loading}
                            className="btn btn-secondary"
                        >
                            Generate PDF
                        </button>
                    </div>

                    {this.state.error && (
                        <div className="error-message">
                            {this.state.error}
                        </div>
                    )}
                </div>
            </div>
        );
    }
}
```

### **Care Management Dashboard Component**

#### **Component Structure**
```javascript
// CareManagementDashboard.js
class CareManagementDashboard extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            carePlans: [],
            medications: [],
            appointments: [],
            loading: true,
            error: null
        };
    }

    componentDidMount() {
        this.loadDashboardData();
    }

    loadDashboardData = async () => {
        try {
            this.setState({ loading: true });
            
            // Load care plans
            const carePlansResponse = await fetch('/api/method/care_placement.care.get_care_plans');
            const carePlansResult = await carePlansResponse.json();
            
            // Load medications
            const medicationsResponse = await fetch('/api/method/care_placement.care.get_medications');
            const medicationsResult = await medicationsResponse.json();
            
            // Load appointments
            const appointmentsResponse = await fetch('/api/method/care_placement.care.get_appointments');
            const appointmentsResult = await appointmentsResponse.json();
            
            this.setState({
                carePlans: carePlansResult.message || [],
                medications: medicationsResult.message || [],
                appointments: appointmentsResult.message || []
            });
        } catch (error) {
            this.setState({ error: 'Failed to load dashboard data' });
        } finally {
            this.setState({ loading: false });
        }
    };

    render() {
        if (this.state.loading) {
            return <div className="loading">Loading dashboard...</div>;
        }

        return (
            <div className="care-management-dashboard">
                <h1>Care Management Dashboard</h1>
                
                <div className="dashboard-grid">
                    {/* Care Plans Section */}
                    <div className="dashboard-section">
                        <h2>Care Plans</h2>
                        <div className="care-plans-list">
                            {this.state.carePlans.map(plan => (
                                <div key={plan.name} className="care-plan-card">
                                    <h3>{plan.patient_name}</h3>
                                    <p><strong>Care Level:</strong> {plan.care_level}</p>
                                    <p><strong>Status:</strong> {plan.status}</p>
                                    <p><strong>Start Date:</strong> {plan.start_date}</p>
                                </div>
                            ))}
                        </div>
                    </div>

                    {/* Medications Section */}
                    <div className="dashboard-section">
                        <h2>Medications</h2>
                        <div className="medications-list">
                            {this.state.medications.map(med => (
                                <div key={med.name} className="medication-card">
                                    <h3>{med.medication_name}</h3>
                                    <p><strong>Dosage:</strong> {med.dosage}</p>
                                    <p><strong>Frequency:</strong> {med.frequency}</p>
                                    <p><strong>Status:</strong> {med.status}</p>
                                </div>
                            ))}
                        </div>
                    </div>

                    {/* Appointments Section */}
                    <div className="dashboard-section">
                        <h2>Upcoming Appointments</h2>
                        <div className="appointments-list">
                            {this.state.appointments.map(apt => (
                                <div key={apt.name} className="appointment-card">
                                    <h3>{apt.appointment_type}</h3>
                                    <p><strong>Date:</strong> {apt.appointment_date}</p>
                                    <p><strong>Provider:</strong> {apt.provider_name}</p>
                                    <p><strong>Status:</strong> {apt.status}</p>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>

                {this.state.error && (
                    <div className="error-message">
                        {this.state.error}
                    </div>
                )}
            </div>
        );
    }
}
```

---

## 🔒 **Security & Compliance Requirements**

### **Data Protection**
- **Encryption**: All sensitive data must be encrypted at rest and in transit
- **Access Control**: Role-based access control (RBAC) implementation
- **Audit Logging**: All user actions must be logged for compliance
- **Data Retention**: Implement data retention policies

### **HIPAA Compliance**
- **PHI Protection**: All patient health information must be protected
- **Access Logging**: Log all access to patient data
- **Data Minimization**: Only collect necessary patient information
- **Secure Communication**: Encrypt all communications

### **GDPR Compliance**
- **Data Consent**: Implement consent management
- **Data Portability**: Allow users to export their data
- **Right to Deletion**: Implement data deletion capabilities
- **Privacy Notices**: Provide clear privacy information

---

## 📊 **Performance Requirements**

### **Response Times**
- **Page Load**: < 3 seconds
- **API Response**: < 1 second
- **Search Results**: < 2 seconds
- **PDF Generation**: < 5 seconds

### **Scalability**
- **Concurrent Users**: Support 10,000+ simultaneous users
- **Database**: Handle 1M+ records
- **File Storage**: Support 100GB+ of documents
- **CDN**: Global content delivery

### **Monitoring**
- **Uptime**: 99.9% availability
- **Error Rate**: < 0.1%
- **Performance Monitoring**: Real-time metrics
- **Alerting**: Automated alert system

---

## 🧪 **Testing Strategy**

### **Unit Testing**
- **API Endpoints**: 100% coverage
- **Business Logic**: 90% coverage
- **Data Validation**: 100% coverage
- **Error Handling**: 100% coverage

### **Integration Testing**
- **Database Operations**: Test all CRUD operations
- **API Integration**: Test all API endpoints
- **Third-party Services**: Test external integrations
- **Authentication**: Test all auth flows

### **User Acceptance Testing**
- **Feature Testing**: Test all new features
- **User Flows**: Test complete user journeys
- **Cross-browser Testing**: Test on major browsers
- **Mobile Testing**: Test on mobile devices

---

## 📈 **Deployment Strategy**

### **Development Environment**
- **Local Development**: Docker containers
- **Staging Environment**: Cloud-based staging
- **Testing Environment**: Automated testing pipeline
- **Code Review**: Mandatory code reviews

### **Production Deployment**
- **Blue-Green Deployment**: Zero-downtime deployments
- **Rollback Strategy**: Quick rollback capability
- **Database Migrations**: Automated migration scripts
- **Monitoring**: Real-time production monitoring

---

*This technical specification document will be updated as development progresses and new requirements emerge.* 