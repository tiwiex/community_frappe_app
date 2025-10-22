import frappe
from frappe.model.document import Document

class CarePatientProfile(Document):
    """Care Patient Profile doctype for managing family members"""
    
    def before_insert(self):
        """Set creation timestamp"""
        if not self.created_at:
            self.created_at = frappe.utils.now_datetime()
    
    def before_save(self):
        """Set update timestamp"""
        self.updated_at = frappe.utils.now_datetime()
    
    def validate(self):
        """Validate patient profile data"""
        if not self.patient_name:
            frappe.throw("Patient name is required")
        
        if not self.user:
            frappe.throw("User is required")
        
        # Validate relationship if provided
        if self.relationship and self.relationship not in ['Spouse', 'Parent', 'Grandparent', 'Sibling', 'Child', 'Other Family', 'Friend', 'Client', 'Other']:
            frappe.throw("Invalid relationship value")
        
        # Validate gender if provided
        if self.gender and self.gender not in ['Male', 'Female', 'Other', 'Prefer not to say']:
            frappe.throw("Invalid gender value")
        
        # Validate care level if provided
        valid_care_levels = ['Independent', 'Home Care', 'Assisted Living', 'Memory Care', 'Skilled Nursing', 'Unknown']
        if self.care_level and self.care_level not in valid_care_levels:
            frappe.throw("Invalid care level value")

@frappe.whitelist()
def get_patient_profiles(user_id=None):
    """Get all patient profiles for a user"""
    try:
        if not user_id:
            user_id = frappe.session.user
        
        if user_id == "Guest":
            return {
                'success': False,
                'message': 'User not authenticated'
            }
        
        # Get patient profiles for the user
        patient_profiles = frappe.get_all(
            "Care Patient Profile",
            filters={"user": user_id},
            fields=["name", "patient_name", "relationship", "date_of_birth", "gender", "primary_diagnosis", "care_level", "created_at"],
            order_by="created_at desc"
        )
        
        return {
            'success': True,
            'message': patient_profiles
        }
    
    except Exception as e:
        frappe.logger().error(f"Error getting patient profiles: {str(e)}")
        return {
            'success': False,
            'message': []
        }

@frappe.whitelist()
def get_patient_profile(patient_id):
    """Get a single patient profile by ID"""
    try:
        if not patient_id:
            return {
                'success': False,
                'message': 'Patient ID is required'
            }
        
        # Check if patient exists
        if not frappe.db.exists("Care Patient Profile", patient_id):
            return {
                'success': False,
                'message': 'Patient not found'
            }
        
        # Get patient profile
        patient = frappe.get_doc("Care Patient Profile", patient_id)
        
        # Check if user has permission to view this patient
        if patient.user != frappe.session.user and frappe.session.user != "Administrator":
            return {
                'success': False,
                'message': 'Permission denied'
            }
        
        return {
            'success': True,
            'message': {
                'name': patient.name,
                'patient_name': patient.patient_name,
                'relationship': patient.relationship,
                'date_of_birth': patient.date_of_birth,
                'gender': patient.gender,
                'primary_diagnosis': patient.primary_diagnosis,
                'care_level': patient.care_level,
                'medical_notes': patient.medical_notes,
                'emergency_contact': patient.emergency_contact,
                'emergency_phone': patient.emergency_phone,
                'notes': patient.notes,
                'created_at': patient.created_at,
                'updated_at': patient.updated_at
            }
        }
    
    except Exception as e:
        frappe.logger().error(f"Error getting patient profile: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to get patient profile: {str(e)}'
        }

@frappe.whitelist()
def create_patient_profile(patient_data):
    """Create a new patient profile"""
    try:
        user_id = frappe.session.user
        
        if user_id == "Guest":
            return {
                'success': False,
                'message': 'User not authenticated'
            }
        
        # Parse patient_data if it's a JSON string
        if isinstance(patient_data, str):
            import json
            patient_data = json.loads(patient_data)
        
        # Create new patient profile
        patient = frappe.new_doc("Care Patient Profile")
        patient.user = user_id
        patient.patient_name = patient_data.get('patient_name', '')
        patient.relationship = patient_data.get('relationship', '')
        patient.date_of_birth = patient_data.get('date_of_birth', '')
        patient.gender = patient_data.get('gender', '')
        patient.primary_diagnosis = patient_data.get('primary_diagnosis', '')
        patient.care_level = patient_data.get('care_level', '')
        patient.address = patient_data.get('address', '')
        patient.city = patient_data.get('city', '')
        patient.state = patient_data.get('state', '')
        patient.zip_code = patient_data.get('zip_code', '')
        patient.medical_notes = patient_data.get('medical_notes', '')
        patient.emergency_contact = patient_data.get('emergency_contact', '')
        patient.emergency_phone = patient_data.get('emergency_phone', '')
        patient.notes = patient_data.get('notes', '')
        
        patient.insert(ignore_permissions=True)
        
        return {
            'success': True,
            'message': 'Patient profile created successfully',
            'patient_id': patient.name
        }
    
    except Exception as e:
        frappe.logger().error(f"Error creating patient profile: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to create patient profile: {str(e)}'
        }

@frappe.whitelist()
def update_patient_profile(patient_id, patient_data):
    """Update patient profile information"""
    try:
        if not frappe.db.exists("Care Patient Profile", patient_id):
            return {
                'success': False,
                'message': 'Patient profile not found'
            }
        
        # Check if user has permission to update this profile
        patient = frappe.get_doc("Care Patient Profile", patient_id)
        if patient.user != frappe.session.user and frappe.session.user != "Administrator":
            return {
                'success': False,
                'message': 'Permission denied'
            }
        
        # Update fields
        for key, value in patient_data.items():
            if hasattr(patient, key):
                setattr(patient, key, value)
        
        patient.save(ignore_permissions=True)
        
        return {
            'success': True,
            'message': 'Patient profile updated successfully'
        }
    
    except Exception as e:
        frappe.logger().error(f"Error updating patient profile: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to update patient profile: {str(e)}'
        }

@frappe.whitelist()
def delete_patient_profile(patient_id):
    """Delete a patient profile"""
    try:
        if not frappe.db.exists("Care Patient Profile", patient_id):
            return {
                'success': False,
                'message': 'Patient profile not found'
            }
        
        # Check if user has permission to delete this profile
        patient = frappe.get_doc("Care Patient Profile", patient_id)
        if patient.user != frappe.session.user and frappe.session.user != "Administrator":
            return {
                'success': False,
                'message': 'Permission denied'
            }
        
        frappe.delete_doc("Care Patient Profile", patient_id, ignore_permissions=True)
        
        return {
            'success': True,
            'message': 'Patient profile deleted successfully'
        }
    
    except Exception as e:
        frappe.logger().error(f"Error deleting patient profile: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to delete patient profile: {str(e)}'
        } 

@frappe.whitelist()
def get_patients_with_assessments():
    """Get patients with their assessment history for dashboard"""
    try:
        current_user = frappe.session.user
        frappe.logger().info(f"get_patients_with_assessments called by user: {current_user}")
        
        # Get all patients for the current user
        patients = frappe.db.sql("""
            SELECT 
                name,
                patient_name,
                relationship,
                date_of_birth,
                gender,
                primary_diagnosis,
                care_level,
                address,
                city,
                state,
                zip_code,
                medical_notes,
                emergency_contact,
                emergency_phone,
                notes,
                created_at,
                updated_at
            FROM `tabCare Patient Profile`
            WHERE user = %s
            ORDER BY created_at DESC
        """, (current_user,), as_dict=True)
        
        # Get all assessments for the current user
        assessments = frappe.db.sql("""
            SELECT 
                name,
                patient_name,
                assessment_date,
                predicted_care_type,
                prediction_confidence,
                status,
                assessed_by,
                creation,
                age,
                gender,
                mmse_score,
                moca_score,
                adl_score,
                iadl_score,
                gds_score,
                primary_diagnosis,
                comorbidities
            FROM `tabPatient Assessment`
            WHERE assessed_by = %s
            ORDER BY creation DESC
        """, (current_user,), as_dict=True)
        
        # Group assessments by patient name
        patient_assessments = {}
        for assessment in assessments:
            patient_name = assessment.patient_name
            if patient_name not in patient_assessments:
                patient_assessments[patient_name] = []
            patient_assessments[patient_name].append(assessment)
        
        # Add assessment history to each patient
        for patient in patients:
            patient['assessments'] = patient_assessments.get(patient.patient_name, [])
            patient['assessment_count'] = len(patient['assessments'])
            patient['last_assessment'] = patient['assessments'][0] if patient['assessments'] else None
        
        return {
            'success': True,
            'message': {
                'patients': patients,
                'total_patients': len(patients),
                'total_assessments': len(assessments),
                'patients_with_assessments': len([p for p in patients if p['assessment_count'] > 0])
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error fetching patients with assessments: {str(e)}")
        return {
            'success': False,
            'message': {
                'patients': [],
                'total_patients': 0,
                'total_assessments': 0,
                'patients_with_assessments': 0
            }
        }

@frappe.whitelist()
def get_admin_stats():
    """Get admin statistics for the admin dashboard"""
    try:
        # Simple access check - allow if user is logged in
        if frappe.session.user == "Guest":
            return {
                'success': False,
                'message': 'Access denied. Please log in.'
            }
        
        # Get total patients
        total_patients = frappe.db.count("Care Patient Profile")
        
        # Get total assessments
        total_assessments = frappe.db.count("Patient Assessment")
        
        # Get patients with assessments
        patients_with_assessments = frappe.db.sql("""
            SELECT DISTINCT patient_name 
            FROM `tabPatient Assessment`
        """, as_dict=True)
        
        return {
            'success': True,
            'message': {
                'total_patients': total_patients,
                'total_assessments': total_assessments,
                'patients_with_assessments': len(patients_with_assessments)
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error getting admin stats: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to get admin stats: {str(e)}'
        }

@frappe.whitelist()
def get_patients_with_recommendations():
    """Get all patients with their latest assessment and care recommendations for admin dashboard"""
    try:
        # Check if user has Care Coordinator role
        if not frappe.has_permission("Care Patient Profile", "read", user=frappe.session.user):
            return {
                'success': False,
                'message': 'Access denied. Care Coordinator role required.'
            }
        
        # Get all patients
        patients = frappe.get_all(
            "Care Patient Profile",
            fields=["name", "patient_name", "city", "state", "zip_code", "care_level", "creation"]
        )
        
        # Get latest assessment and recommendations for each patient
        for patient in patients:
            # Get latest assessment
            latest_assessment = frappe.get_all(
                "Patient Assessment",
                filters={"patient_name": patient.patient_name},
                fields=["name", "creation", "predicted_care_type", "assessment_type"],
                order_by="creation desc",
                limit=1
            )
            
            if latest_assessment:
                patient["latest_assessment"] = latest_assessment[0]
                
                # Get care recommendations for this patient
                if patient.zip_code and latest_assessment[0].predicted_care_type:
                    from care_placement.care_placement.doctype.care_home.care_home import get_nearby_care_homes
                    
                    nearby_result = get_nearby_care_homes(
                        patient_zip_code=patient.zip_code,
                        radius_miles=25,
                        care_level=latest_assessment[0].predicted_care_type,
                        max_results=3
                    )
                    
                    if nearby_result['success']:
                        patient["recommendations"] = nearby_result['message']['care_homes']
                    else:
                        patient["recommendations"] = []
                else:
                    patient["recommendations"] = []
            else:
                patient["latest_assessment"] = None
                patient["recommendations"] = []
        
        return {
            'success': True,
            'message': {
                'patients': patients
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error getting patients with recommendations: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to get patients with recommendations: {str(e)}'
        }

@frappe.whitelist()
def get_all_patients_admin():
    """Get all patients with their latest assessment for admin dashboard table view"""
    try:
        # Simple access check - allow if user is logged in
        if frappe.session.user == "Guest":
            return {
                'success': False,
                'message': 'Access denied. Please log in.'
            }
        
        # Get all patients using SQL for better compatibility
        patients = frappe.db.sql("""
            SELECT 
                name, patient_name, 
                COALESCE(city, 'Not specified') as city,
                COALESCE(state, 'Not specified') as state,
                COALESCE(zip_code, '') as zip_code,
                COALESCE(care_level, 'Not specified') as care_level,
                creation, user
            FROM `tabCare Patient Profile`
            ORDER BY creation DESC
        """, as_dict=True)
        
        # Get latest assessment for each patient
        for patient in patients:
            latest_assessment = frappe.db.sql("""
                SELECT 
                    name, creation, predicted_care_type
                FROM `tabPatient Assessment`
                WHERE patient_name = %s
                ORDER BY creation DESC
                LIMIT 1
            """, (patient.patient_name,), as_dict=True)
            
            if latest_assessment:
                patient["latest_assessment"] = latest_assessment[0]
            else:
                patient["latest_assessment"] = None
        
        return {
            'success': True,
            'message': {
                'patients': patients
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error getting all patients for admin: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to get patients: {str(e)}'
        }

@frappe.whitelist()
def debug_current_user():
    """Debug endpoint to check current user session"""
    try:
        return {
            'success': True,
            'message': {
                'user': frappe.session.user,
                'session_data': frappe.session.data,
                'is_guest': frappe.session.user == 'Guest'
            }
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'Error: {str(e)}'
        }

@frappe.whitelist()
def update_patient_zip_code(patient_id, zip_code):
    """Update patient ZIP code for admin dashboard"""
    try:
        # Simple access check - allow if user is logged in
        if frappe.session.user == "Guest":
            return {
                'success': False,
                'message': 'Access denied. Please log in.'
            }
        
        # Parse JSON if needed
        if isinstance(patient_id, str):
            import json
            try:
                data = json.loads(patient_id)
                patient_id = data.get('patient_id')
                zip_code = data.get('zip_code')
            except:
                pass
        
        if not patient_id or not zip_code:
            return {
                'success': False,
                'message': 'Patient ID and ZIP code are required'
            }
        
        # Update patient ZIP code
        frappe.db.set_value("Care Patient Profile", patient_id, "zip_code", zip_code)
        frappe.db.commit()
        
        return {
            'success': True,
            'message': 'ZIP code updated successfully'
        }
        
    except Exception as e:
        frappe.logger().error(f"Error updating patient ZIP code: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to update ZIP code: {str(e)}'
        } 