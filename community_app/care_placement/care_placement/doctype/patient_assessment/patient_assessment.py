# -*- coding: utf-8 -*-
"""
Patient Assessment DocType Controller
Handles business logic for patient assessments and ML predictions
"""

import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint
from care_placement.ml_predictor import get_predictor

class PatientAssessment(Document):
    """Patient Assessment Document Controller"""
    
    def validate(self):
        """Validate patient assessment data"""
        self.validate_scores()
        self.calculate_derived_scores()
        self.set_priority()
    
    def validate_scores(self):
        """Validate assessment scores are within valid ranges"""
        # MMSE Score validation
        if self.mmse_score < 0 or self.mmse_score > 30:
            frappe.throw("MMSE Score must be between 0 and 30")
        
        # MoCA Score validation
        if self.moca_score < 0 or self.moca_score > 30:
            frappe.throw("MoCA Score must be between 0 and 30")
        
        # ADL Score validation
        if self.adl_score < 0 or self.adl_score > 6:
            frappe.throw("ADL Score must be between 0 and 6")
        
        # IADL Score validation
        if self.iadl_score < 0 or self.iadl_score > 8:
            frappe.throw("IADL Score must be between 0 and 8")
        
        # GDS Score validation
        if self.gds_score < 0 or self.gds_score > 15:
            frappe.throw("GDS Score must be between 0 and 15")
        
        # Age validation
        if self.age < 18 or self.age > 120:
            frappe.throw("Age must be between 18 and 120")
        
        # Comorbidities validation
        if self.comorbidities < 0:
            frappe.throw("Number of comorbidities cannot be negative")
    
    def calculate_derived_scores(self):
        """Calculate derived scores automatically"""
        # Functional Dependency Score
        self.functional_dependency = (6 - self.adl_score) + (8 - self.iadl_score)
        
        # Care Complexity Index
        complexity_score = 0
        
        if self.mmse_score < 20:
            complexity_score += 2
        if self.adl_score < 4:
            complexity_score += 2
        if self.fall_risk == 'High':
            complexity_score += 2
        if self.comorbidities > 3:
            complexity_score += 2
        if self.social_support == 'Low':
            complexity_score += 1
        
        self.care_complexity_index = complexity_score
    
    def set_priority(self):
        """Set assessment priority based on risk factors"""
        if not self.priority or self.priority == "Medium":
            # High priority conditions
            if (self.mmse_score < 15 or 
                self.fall_risk == 'High' or 
                self.care_complexity_index >= 8 or
                self.functional_dependency >= 10):
                self.priority = "High"
            
            # Urgent priority conditions
            elif (self.mmse_score < 10 or 
                  self.adl_score <= 2 or
                  self.care_complexity_index >= 10):
                self.priority = "Urgent"
            
            # Low priority conditions
            elif (self.mmse_score >= 25 and 
                  self.adl_score >= 5 and 
                  self.fall_risk == 'Low'):
                self.priority = "Low"
    
    def after_insert(self):
        """Actions after document creation"""
        # Skip auto-prediction if this is from web form (prediction already provided)
        if hasattr(self, '_skip_auto_prediction') and self._skip_auto_prediction:
            return

        # Auto-trigger prediction if all required fields are filled
        if self.is_complete_assessment():
            self.trigger_ml_prediction()
    
    def on_update(self):
        """Actions after document update"""
        # Skip auto-prediction if this is from web form (prediction already provided)
        if hasattr(self, '_skip_auto_prediction') and self._skip_auto_prediction:
            return

        # Re-trigger prediction if assessment data changed
        if self.has_value_changed(['mmse_score', 'moca_score', 'adl_score', 'iadl_score',
                                  'mobility', 'fall_risk', 'gds_score', 'primary_diagnosis']):
            if self.is_complete_assessment():
                self.trigger_ml_prediction()
    
    def is_complete_assessment(self):
        """Check if assessment has all required fields for ML prediction"""
        required_fields = [
            'age', 'gender', 'mmse_score', 'moca_score', 'adl_score', 'iadl_score',
            'mobility', 'fall_risk', 'gds_score', 'social_support', 'living_situation',
            'primary_diagnosis', 'comorbidities'
        ]
        
        for field in required_fields:
            if not self.get(field):
                return False
        return True
    
    def trigger_ml_prediction(self):
        """Trigger ML prediction for this assessment"""
        try:
            # Import here to avoid circular imports
            from care_placement.ml_predictor import predict_care_placement
            
            # Set prediction status to pending
            self.prediction_status = 'Pending'
            self.save()
            
            # Make prediction in background
            frappe.enqueue(
                method=predict_care_placement,
                queue='default',
                timeout=300,
                patient_assessment_name=self.name
            )
            
        except Exception as e:
            frappe.logger().error(f"Failed to trigger ML prediction: {str(e)}")
            self.prediction_status = 'Error'
            self.save()
    
    def get_prediction_summary(self):
        """Get formatted prediction summary"""
        if not self.predicted_care_type:
            return "No prediction available"
        
        care_type_display = self.predicted_care_type.replace('_', ' ').title()
        confidence = flt(self.prediction_confidence, 1)
        
        return f"{care_type_display} ({confidence}% confidence)"
    
    def get_risk_level(self):
        """Get overall risk level based on assessment"""
        if self.care_complexity_index >= 8:
            return "High Risk"
        elif self.care_complexity_index >= 5:
            return "Medium Risk"
        else:
            return "Low Risk"
    
    def get_clinical_alerts(self):
        """Get list of clinical alerts based on assessment"""
        alerts = []
        
        # Cognitive alerts
        if self.mmse_score < 15:
            alerts.append("Severe cognitive impairment detected")
        elif self.mmse_score < 20:
            alerts.append("Moderate cognitive impairment detected")
        
        # Functional alerts
        if self.adl_score <= 2:
            alerts.append("Severe functional dependency")
        elif self.adl_score <= 4:
            alerts.append("Moderate functional dependency")
        
        # Safety alerts
        if self.fall_risk == 'High':
            alerts.append("High fall risk - safety measures required")
        
        # Mental health alerts
        if self.gds_score >= 10:
            alerts.append("Severe depression symptoms")
        elif self.gds_score >= 6:
            alerts.append("Moderate depression symptoms")
        
        # Social alerts
        if self.social_support == 'Low' and self.living_situation == 'Alone':
            alerts.append("Limited social support - isolation risk")
        
        return alerts

# Server-side methods for client-side calls

@frappe.whitelist()
def make_prediction(doc_name):
    """Manual prediction trigger from client"""
    try:
        doc = frappe.get_doc("Patient Assessment", doc_name)
        
        if not doc.is_complete_assessment():
            return {
                'success': False,
                'message': 'Assessment is incomplete. Please fill all required fields.'
            }
        
        doc.trigger_ml_prediction()
        
        return {
            'success': True,
            'message': 'Prediction initiated. Results will be available shortly.'
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': str(e)
        }

@frappe.whitelist()
def update_prediction(doc_name):
    """Update prediction for existing assessment"""
    return make_prediction(doc_name)

@frappe.whitelist()
def get_assessment_summary(doc_name):
    """Get comprehensive assessment summary"""
    try:
        doc = frappe.get_doc("Patient Assessment", doc_name)
        
        # Return the assessment data in the format expected by the frontend
        return {
            'success': True,
            'message': {
                'name': doc.name,
                'patient_name': doc.patient_name,
                'age': doc.age,
                'gender': doc.gender,
                'assessment_date': str(doc.assessment_date) if doc.assessment_date else None,
                'predicted_care_type': doc.predicted_care_type,
                'prediction_confidence': doc.prediction_confidence,
                'status': doc.status,
                'assessed_by': doc.assessed_by,
                'creation': str(doc.creation),
                'mmse_score': doc.mmse_score,
                'moca_score': doc.moca_score,
                'adl_score': doc.adl_score,
                'iadl_score': doc.iadl_score,
                'gds_score': doc.gds_score,
                'primary_diagnosis': doc.primary_diagnosis,
                'comorbidities': doc.comorbidities,
                'mobility': doc.mobility,
                'fall_risk': doc.fall_risk,
                'social_support': doc.social_support,
                'living_situation': doc.living_situation,
                'model_version': doc.model_version
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error getting assessment summary: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to get assessment summary: {str(e)}'
        }

@frappe.whitelist()
def get_similar_cases(doc_name, limit=5):
    """Find similar patient cases for comparison"""
    try:
        doc = frappe.get_doc("Patient Assessment", doc_name)

        # Find similar cases based on age, MMSE, and care complexity
        similar_cases = frappe.db.sql("""
            SELECT name, patient_name, age, mmse_score, predicted_care_type,
                   prediction_confidence, care_complexity_index
            FROM `tabPatient Assessment`
            WHERE name != %(current_doc)s
            AND predicted_care_type IS NOT NULL
            AND ABS(age - %(age)s) <= 5
            AND ABS(mmse_score - %(mmse)s) <= 3
            AND ABS(care_complexity_index - %(complexity)s) <= 2
            ORDER BY
                ABS(age - %(age)s) +
                ABS(mmse_score - %(mmse)s) +
                ABS(care_complexity_index - %(complexity)s)
            LIMIT %(limit)s
        """, {
            'current_doc': doc_name,
            'age': doc.age,
            'mmse': doc.mmse_score,
            'complexity': doc.care_complexity_index,
            'limit': limit
        }, as_dict=True)

        return {
            'success': True,
            'similar_cases': similar_cases
        }

    except Exception as e:
        return {
            'success': False,
            'message': str(e)
        }

@frappe.whitelist()
def save_web_assessment(assessment_data=None, assessment_type="web", prediction_result=None):
    """Save assessment data from web forms"""
    try:
        # Store original user before changing permissions
        original_user = frappe.session.user
        frappe.logger().info(f"Original user: {original_user}")
        
        # Set permissions for guest access
        frappe.local.flags.ignore_csrf = True
        frappe.set_user("Administrator")
        frappe.local.flags.ignore_permissions = True
        
        frappe.logger().info(f"Set user to Administrator and ignored permissions")
        
        # Debug: Log all received parameters
        frappe.logger().info(f"save_web_assessment called with:")
        frappe.logger().info(f"  assessment_data: {assessment_data}")
        frappe.logger().info(f"  assessment_type: {assessment_type}")
        frappe.logger().info(f"  prediction_result: {prediction_result}")
        frappe.logger().info(f"  frappe.form_dict: {frappe.form_dict}")

        # Check if assessment_data is provided
        if not assessment_data:
            return {
                'success': False,
                'message': 'No assessment data provided'
            }

        # Parse assessment data if it's a string
        if isinstance(assessment_data, str):
            import json
            assessment_data = json.loads(assessment_data)

        # Create new Patient Assessment document
        doc = frappe.new_doc("Patient Assessment")

        # Set basic information with consistent naming
        if assessment_type == "family":
            default_name = "Family Assessment Patient"
            default_id_prefix = "FAM"
        else:
            default_name = "Professional Assessment Patient"
            default_id_prefix = "PRO"

        doc.patient_name = assessment_data.get('patient_name', default_name)
        doc.patient_id = assessment_data.get('patient_id', f"{default_id_prefix}-{frappe.utils.now()}")
        doc.assessment_date = frappe.utils.today()
        doc.assessed_by = original_user if original_user != 'Guest' else 'System'
        doc.status = "Completed"

        # Helper function to safely get and convert values
        def safe_get_int(key, default):
            value = assessment_data.get(key, default)
            if isinstance(value, list):
                value = value[0] if value else default
            try:
                return int(value)
            except (ValueError, TypeError):
                return default

        def safe_get_str(key, default):
            value = assessment_data.get(key, default)
            if isinstance(value, list):
                value = value[0] if value else default
            return str(value) if value is not None else default

        # Set assessment data with safe conversion
        doc.age = safe_get_int('age', 75)
        doc.gender = safe_get_str('gender', 'Female')
        doc.mmse_score = safe_get_int('mmse_score', 20)
        doc.moca_score = safe_get_int('moca_score', 18)
        doc.adl_score = safe_get_int('adl_score', 4)
        doc.iadl_score = safe_get_int('iadl_score', 4)
        doc.gds_score = safe_get_int('gds_score', 5)
        doc.comorbidities = safe_get_int('comorbidities', 2)

        # Set categorical data with safe conversion
        doc.mobility = safe_get_str('mobility', 'Independent')
        doc.fall_risk = safe_get_str('fall_risk', 'Low')
        doc.social_support = safe_get_str('social_support', 'Medium')
        doc.living_situation = safe_get_str('living_situation', 'With_Family')
        doc.primary_diagnosis = safe_get_str('primary_diagnosis', 'Other')

        # Add notes about assessment type
        doc.clinical_notes = f"Assessment completed via {assessment_type} interface on {frappe.utils.now()}"

        # Set flag to skip auto-prediction if we have prediction results
        if prediction_result or frappe.form_dict.get('prediction_result'):
            doc._skip_auto_prediction = True

        # Save the document (this will trigger validation and derived calculations)
        doc.insert(ignore_permissions=True)

        # Use prediction result if provided, otherwise make new prediction
        # Also check frappe.form_dict in case parameter wasn't passed correctly
        if not prediction_result:
            prediction_result = frappe.form_dict.get('prediction_result')

        if prediction_result:
            try:
                frappe.logger().info(f"Received prediction_result: {prediction_result}")
                frappe.logger().info(f"Type of prediction_result: {type(prediction_result)}")

                # Parse prediction result if it's a string
                if isinstance(prediction_result, str):
                    import json
                    prediction_result = json.loads(prediction_result)

                frappe.logger().info(f"Parsed prediction_result: {prediction_result}")

                # Update document with provided prediction results
                doc.prediction_status = 'Completed'
                doc.predicted_care_type = prediction_result.get('prediction', 'Independent_Living')

                # Ensure confidence is stored as percentage (0-100)
                confidence_value = prediction_result.get('confidence', 0)
                frappe.logger().info(f"Confidence value: {confidence_value}")

                if confidence_value <= 1.0:
                    # Convert from decimal (0.85) to percentage (85)
                    doc.prediction_confidence = confidence_value * 100
                else:
                    # Already a percentage
                    doc.prediction_confidence = confidence_value

                doc.prediction_date = frappe.utils.now()
                doc.model_version = prediction_result.get('model_version', '1.0.0')
                doc.save()

                frappe.logger().info(f"Saved prediction: {doc.predicted_care_type}, confidence: {doc.prediction_confidence}")

                return {
                    'success': True,
                    'message': 'Assessment saved successfully',
                    'document_name': doc.name,
                    'prediction_result': prediction_result
                }

            except Exception as e:
                frappe.logger().error(f"Error processing prediction result: {str(e)}")
                frappe.logger().error(f"Prediction result was: {prediction_result}")
                # Fall back to making new prediction
                pass

        # Get ML prediction if not provided or if processing failed
        from care_placement.ml_predictor import get_predictor
        predictor = get_predictor()

        if predictor.model_loaded:
            # Prepare data for prediction
            prediction_data = {
                'age': doc.age,
                'gender': doc.gender,
                'mmse_score': doc.mmse_score,
                'moca_score': doc.moca_score,
                'adl_score': doc.adl_score,
                'iadl_score': doc.iadl_score,
                'mobility': doc.mobility,
                'fall_risk': doc.fall_risk,
                'gds_score': doc.gds_score,
                'social_support': doc.social_support,
                'living_situation': doc.living_situation,
                'primary_diagnosis': doc.primary_diagnosis,
                'comorbidities': doc.comorbidities
            }

            # Make prediction
            result = predictor.predict_care_placement(prediction_data)

            if result['success']:
                # Update document with prediction results
                doc.prediction_status = 'Completed'
                doc.predicted_care_type = result['prediction']
                # Ensure confidence is stored as percentage (0-100)
                confidence_value = result['confidence']
                if confidence_value <= 1.0:
                    # Convert from decimal (0.85) to percentage (85)
                    doc.prediction_confidence = confidence_value * 100
                else:
                    # Already a percentage
                    doc.prediction_confidence = confidence_value
                doc.prediction_date = frappe.utils.now()
                doc.model_version = result.get('model_version', '1.0.0')
                doc.save()

                return {
                    'success': True,
                    'message': 'Assessment saved successfully',
                    'document_name': doc.name,
                    'prediction_result': result
                }
            else:
                # Save without prediction
                doc.prediction_status = 'Error'
                doc.save()

                return {
                    'success': True,
                    'message': 'Assessment saved but prediction failed',
                    'document_name': doc.name,
                    'prediction_error': result.get('error')
                }
        else:
            return {
                'success': True,
                'message': 'Assessment saved but ML model not available',
                'document_name': doc.name
            }

    except Exception as e:
        frappe.logger().error(f"Error saving web assessment: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to save assessment: {str(e)}'
        }


@frappe.whitelist()
def get_user_assessments():
    """Get all assessments for the current user"""
    try:
        # Get current user
        current_user = frappe.session.user
        
        # Query assessments created by the current user
        assessments = frappe.db.sql("""
            SELECT 
                name,
                patient_name,
                patient_id,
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
        
        # Format the data for frontend
        formatted_assessments = []
        for assessment in assessments:
            formatted_assessments.append({
                'name': assessment.name,
                'patient_name': assessment.patient_name or 'Unknown Patient',
                'patient_id': assessment.patient_id,
                'assessment_date': str(assessment.assessment_date) if assessment.assessment_date else str(assessment.creation.date()),
                'predicted_care_type': assessment.predicted_care_type or 'Not Predicted',
                'prediction_confidence': assessment.prediction_confidence or 0,
                'prediction_result': assessment.predicted_care_type or 'Not Predicted',
                'status': assessment.status,
                'assessed_by': assessment.assessed_by or 'System',
                'assessment_type': 'Professional',  # Default type
                'creation': str(assessment.creation),
                'age': assessment.age,
                'gender': assessment.gender,
                'mmse_score': assessment.mmse_score,
                'moca_score': assessment.moca_score,
                'adl_score': assessment.adl_score,
                'iadl_score': assessment.iadl_score,
                'gds_score': assessment.gds_score,
                'primary_diagnosis': assessment.primary_diagnosis,
                'comorbidities': assessment.comorbidities
            })
        
        return {
            'success': True,
            'message': formatted_assessments
        }
        
    except Exception as e:
        frappe.logger().error(f"Error fetching user assessments: {str(e)}")
        return {
            'success': False,
            'message': []
        }
