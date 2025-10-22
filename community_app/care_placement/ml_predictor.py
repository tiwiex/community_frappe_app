# -*- coding: utf-8 -*-
"""
ML Prediction Engine for Care Placement
Integrates trained models with Frappe framework
"""

import frappe
import pandas as pd
import numpy as np
import joblib
import os
from frappe import _
from frappe.utils import now_datetime, flt
import json
# Add this import after the existing imports
try:
    from care_placement.deepseek_service import DeepSeekService
except ImportError:
    DeepSeekService = None
    frappe.logger().warning("DeepSeekService not available")

class MLPredictor:
    """Machine Learning Prediction Engine"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.label_encoder = None
        self.feature_names = None
        self.feature_importance = None
        self.model_loaded = False
        self.load_models()
    
    def get_model_path(self, filename):
        """Get full path to model file"""
        app_path = frappe.get_app_path("care_placement")
        return os.path.join(app_path, "care_placement", "models", filename)
    
    def load_models(self, model_version="original"):
        """Load ML models and components for specified version"""
        try:
            # Determine file suffix based on version
            suffix = "-v1" if model_version == "v1" else ""

            # Log the paths being used for debugging
            model_path = self.get_model_path(f"best_model{suffix}.pkl")
            frappe.logger().info(f"Attempting to load model from: {model_path}")
            frappe.logger().info(f"Model file exists: {os.path.exists(model_path)}")

            self.model = joblib.load(self.get_model_path(f"best_model{suffix}.pkl"))
            self.scaler = joblib.load(self.get_model_path(f"scaler{suffix}.pkl"))
            self.label_encoder = joblib.load(self.get_model_path(f"label_encoder{suffix}.pkl"))
            self.feature_names = joblib.load(self.get_model_path(f"feature_names{suffix}.pkl"))
            self.feature_importance = joblib.load(self.get_model_path(f"feature_importance{suffix}.pkl"))
            self.model_loaded = True
            self.model_version = model_version
            frappe.logger().info(f"ML models loaded successfully (version: {model_version})")
        except Exception as e:
            frappe.logger().error(f"Failed to load ML models (version: {model_version}): {str(e)}")
            frappe.logger().error(f"Model path attempted: {self.get_model_path(f'best_model{suffix}.pkl')}")
            self.model_loaded = False
    
    def calculate_derived_features(self, patient_data):
        """Calculate derived features like in training"""
        # Functional Dependency Score
        functional_dependency = (6 - patient_data.get('adl_score', 6)) + (8 - patient_data.get('iadl_score', 8))
        
        # Care Complexity Index
        complexity_score = 0
        if patient_data.get('mmse_score', 30) < 20:
            complexity_score += 2
        if patient_data.get('adl_score', 6) < 4:
            complexity_score += 2
        if patient_data.get('fall_risk') == 'High':
            complexity_score += 2
        if patient_data.get('comorbidities', 0) > 3:
            complexity_score += 2
        if patient_data.get('social_support') == 'Low':
            complexity_score += 1
        
        patient_data['functional_dependency'] = functional_dependency
        patient_data['care_complexity_index'] = complexity_score
        
        return patient_data
    
    def preprocess_patient_data(self, patient_data):
        """Convert patient data to model input format with exact feature mapping"""
        if not self.model_loaded:
            raise Exception("ML models not loaded")

        # Initialize all 55 features to 0
        features = {feature: 0 for feature in self.feature_names}

        # Map direct numeric features
        features['Age'] = int(patient_data.get('age', 75))
        features['MMSE'] = int(patient_data.get('mmse_score', 20))
        features['MoCA'] = int(patient_data.get('moca_score', 18))
        features['ADL'] = int(patient_data.get('adl_score', 4))
        features['IADL'] = int(patient_data.get('iadl_score', 4))
        features['GDS'] = int(patient_data.get('gds_score', 5))
        features['Comorbidities'] = int(patient_data.get('comorbidities', 2))

        # Calculate derived features
        adl = features['ADL']
        iadl = features['IADL']
        mmse = features['MMSE']
        comorbidities = features['Comorbidities']

        features['FunctionalDependency'] = (6 - adl) + (8 - iadl)

        # Care complexity calculation
        complexity = 0
        if mmse < 20: complexity += 2
        if adl < 4: complexity += 2
        if patient_data.get('fall_risk') == 'High': complexity += 1
        if comorbidities > 3: complexity += 2
        features['CareComplexityIndex'] = complexity

        # Set reasonable defaults for other numeric features
        features['Medications'] = min(comorbidities + 2, 10)
        features['HospitalAdmissions'] = min(comorbidities, 3)
        features['SocialVulnerabilityIndex'] = 2
        features['Income'] = 25000
        features['Caregiver'] = 1 if patient_data.get('social_support') != 'None' else 0
        features['CareFacilityStays'] = 0
        features['CommunityServices'] = 0
        features['HomeCare'] = 0
        features['Incontinence'] = 0
        features['FallHistory'] = 1 if patient_data.get('fall_risk') in ['Medium', 'High'] else 0

        # Map categorical features to exact model feature names
        gender = patient_data.get('gender', 'Female')
        features['Gender_Male'] = 1 if gender == 'Male' else 0

        mobility = patient_data.get('mobility', 'Independent')
        features['Mobility_Independent'] = 1 if mobility == 'Independent' else 0
        features['Mobility_Walker'] = 1 if mobility == 'Walker' else 0
        features['Mobility_Wheelchair'] = 1 if mobility == 'Wheelchair' else 0

        fall_risk = patient_data.get('fall_risk', 'Low')
        features['FallRisk_Low'] = 1 if fall_risk == 'Low' else 0
        features['FallRisk_Medium'] = 1 if fall_risk == 'Medium' else 0

        social_support = patient_data.get('social_support', 'Moderate')
        features['SocialSupport_Low'] = 1 if social_support == 'Low' else 0
        features['SocialSupport_Moderate'] = 1 if social_support == 'Moderate' else 0
        features['SocialSupport_None'] = 1 if social_support == 'None' else 0

        living_situation = patient_data.get('living_situation', 'With Spouse')
        features['LivingArrangement_With Spouse'] = 1 if living_situation == 'With Spouse' else 0
        features['LivingArrangement_With Family'] = 1 if living_situation == 'With Family' else 0
        features['LivingArrangement_Assisted Living'] = 1 if living_situation == 'Assisted Living' else 0

        primary_diagnosis = patient_data.get('primary_diagnosis', 'None')
        features['Diagnosis_Dementia'] = 1 if primary_diagnosis == 'Dementia' else 0
        features['Diagnosis_Stroke'] = 1 if primary_diagnosis == 'Stroke' else 0
        features['Diagnosis_Diabetes'] = 1 if primary_diagnosis == 'Diabetes' else 0
        features['Diagnosis_COPD'] = 1 if primary_diagnosis == 'COPD' else 0
        features['Diagnosis_Parkinson'] = 1 if primary_diagnosis == 'Parkinson' else 0
        features['Diagnosis_None'] = 1 if primary_diagnosis == 'None' else 0

        # Set reasonable defaults for remaining categorical features
        features['MaritalStatus_Widowed'] = 1
        features['Education_High School'] = 1
        features['HomeSafety_Safe'] = 1
        features['Insurance_Public'] = 1
        features['SupportServices_Moderate'] = 1
        features['IsolationRisk_Low'] = 1 if social_support in ['Moderate', 'High'] else 0
        features['IsolationRisk_Medium'] = 1 if social_support == 'Low' else 0
        features['Accessibility_None'] = 1

        # Convert to DataFrame with exact feature order
        input_df = pd.DataFrame([features])
        input_df = input_df[self.feature_names]  # Ensure exact order

        return input_df
    
    def predict_care_placement(self, patient_data):
        """Make care placement prediction"""
        try:
            if not self.model_loaded:
                return {
                    'success': False,
                    'error': 'ML models not loaded'
                }
            
            # Preprocess input
            input_df = self.preprocess_patient_data(patient_data)
            
            # Scale features
            input_scaled = self.scaler.transform(input_df)
            
            # Make prediction
            prediction = self.model.predict(input_scaled)
            probabilities = self.model.predict_proba(input_scaled)
            
            # Get prediction details
            predicted_class = self.label_encoder.inverse_transform([prediction[0]])[0]
            confidence = float(max(probabilities[0]))
            
            # Create probability dictionary
            prob_dict = {}
            for i, class_name in enumerate(self.label_encoder.classes_):
                prob_dict[class_name] = float(probabilities[0][i])
            
            # Get top contributing features with original values
            feature_contributions = self.get_feature_contributions_with_original_values(patient_data)
            
            # Determine model version
            model_version = '2.0.0' if hasattr(self, 'model_version') and self.model_version == 'v1' else '1.0.0'

            return {
                'success': True,
                'prediction': predicted_class,
                'confidence': confidence,
                'probabilities': prob_dict,
                'feature_contributions': feature_contributions,
                'model_version': model_version,
                'prediction_date': now_datetime()
            }
            
        except Exception as e:
            frappe.logger().error(f"Prediction error: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_feature_contributions(self, patient_features):
        """Get top contributing features for this prediction"""
        try:
            # Get feature importance scores
            importance_dict = dict(zip(self.feature_names, self.model.feature_importances_))
            
            # Get patient's feature values
            contributions = []
            for feature in self.feature_names[:10]:  # Top 10 features
                if feature in self.feature_importance['Feature'].values:
                    importance = importance_dict.get(feature, 0)
                    value = patient_features.get(feature, 0)
                    contributions.append({
                        'feature': feature,
                        'importance': float(importance),
                        'value': float(value)
                    })
            
            return sorted(contributions, key=lambda x: x['importance'], reverse=True)[:5]
            
        except Exception as e:
            frappe.logger().error(f"Feature contribution error: {str(e)}")
            return []

    def get_feature_contributions_with_original_values(self, patient_data):
        """Get top contributing features with original form values"""
        try:
            # Get feature importance scores
            importance_dict = dict(zip(self.feature_names, self.model.feature_importances_))

            # Map ML model features to form data (only features we can actually show)
            def get_feature_display_value(feature_name):
                # Direct numeric mappings
                if feature_name == 'Age':
                    return patient_data.get('age')
                elif feature_name == 'MMSE':
                    return patient_data.get('mmse_score')
                elif feature_name == 'MoCA':
                    return patient_data.get('moca_score')
                elif feature_name == 'ADL':
                    return patient_data.get('adl_score')
                elif feature_name == 'IADL':
                    return patient_data.get('iadl_score')
                elif feature_name == 'GDS':
                    return patient_data.get('gds_score')
                elif feature_name == 'Comorbidities':
                    return patient_data.get('comorbidities')

                # Categorical mappings
                elif feature_name == 'Gender_Male':
                    return 'Yes' if patient_data.get('gender') == 'Male' else 'No'
                elif feature_name.startswith('Mobility_'):
                    mobility_type = feature_name.replace('Mobility_', '')
                    return 'Yes' if patient_data.get('mobility') == mobility_type else 'No'
                elif feature_name.startswith('SocialSupport_'):
                    support_type = feature_name.replace('SocialSupport_', '')
                    return 'Yes' if patient_data.get('social_support') == support_type else 'No'
                elif feature_name.startswith('FallRisk_'):
                    risk_type = feature_name.replace('FallRisk_', '')
                    return 'Yes' if patient_data.get('fall_risk') == risk_type else 'No'
                elif feature_name.startswith('LivingArrangement_'):
                    living_type = feature_name.replace('LivingArrangement_', '')
                    return 'Yes' if patient_data.get('living_situation') == living_type else 'No'
                elif feature_name.startswith('Diagnosis_'):
                    diagnosis_type = feature_name.replace('Diagnosis_', '')
                    return 'Yes' if patient_data.get('primary_diagnosis') == diagnosis_type else 'No'

                # Features not available in form - return None to skip
                else:
                    return None

            contributions = []
            for feature in self.feature_names:
                importance = importance_dict.get(feature, 0)
                if importance > 0.02:  # Only show significant features
                    display_value = get_feature_display_value(feature)

                    # Only include features we can actually display
                    if display_value is not None:
                        contributions.append({
                            'feature': feature,
                            'importance': float(importance),
                            'value': display_value
                        })

            return sorted(contributions, key=lambda x: x['importance'], reverse=True)[:5]

        except Exception as e:
            frappe.logger().error(f"Feature contribution with original values error: {str(e)}")
            return []

    def predict_care_placement_with_deepseek(self, patient_data, use_deepseek=False):
        """Enhanced prediction with DeepSeek option"""
        try:
            # Check if DeepSeek should be used and is available
            if use_deepseek and DeepSeekService is not None:
                try:
                    deepseek_service = DeepSeekService()
                    
                    # Check if DeepSeek is properly configured
                    if deepseek_service.is_configured():
                        frappe.logger().info("Using DeepSeek for care placement prediction")
                        deepseek_result = deepseek_service.predict_care_placement(patient_data)
                        
                        if deepseek_result['success']:
                            return deepseek_result
                        else:
                            frappe.logger().warning(f"DeepSeek prediction failed: {deepseek_result.get('error', 'Unknown error')}")
                            
                            # Check if fallback is enabled
                            if deepseek_service.fallback_to_ml:
                                frappe.logger().info("Falling back to traditional ML prediction")
                            else:
                                return deepseek_result  # Return the error without fallback
                    else:
                        frappe.logger().warning("DeepSeek not properly configured, using ML fallback")
                except Exception as deepseek_error:
                    frappe.logger().error(f"DeepSeek service error: {str(deepseek_error)}")
                    # Continue to fallback
            elif use_deepseek and DeepSeekService is None:
                frappe.logger().warning("DeepSeek requested but not available, using ML fallback")
            
            # Fallback to traditional ML prediction
            frappe.logger().info("Using traditional ML prediction")
            return self.predict_care_placement(patient_data)
            
        except Exception as e:
            frappe.logger().error(f"Enhanced prediction error: {str(e)}")
            import traceback
            frappe.logger().error(f"Traceback: {traceback.format_exc()}")
            # Fallback to traditional ML
            return self.predict_care_placement(patient_data)

# Global predictor instance
_predictor = None

def get_predictor():
    """Get global predictor instance"""
    global _predictor
    if _predictor is None:
        _predictor = MLPredictor()
    return _predictor

@frappe.whitelist(allow_guest=True)
def predict_care_placement(patient_assessment_name):
    """API endpoint for care placement prediction"""
    try:
        # Get patient assessment document
        doc = frappe.get_doc("Patient Assessment", patient_assessment_name)
        
        # Prepare patient data
        patient_data = {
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
        predictor = get_predictor()
        result = predictor.predict_care_placement(patient_data)
        
        if result['success']:
            # Update patient assessment with results
            doc.prediction_status = 'Completed'
            doc.predicted_care_type = result['prediction']
            doc.prediction_confidence = result['confidence'] * 100
            doc.prediction_date = result['prediction_date']
            doc.model_version = result['model_version']
            doc.save()
            
            # Create prediction record
            create_prediction_record(doc, result)
            
            frappe.db.commit()
            
            return {
                'success': True,
                'message': 'Prediction completed successfully',
                'data': result
            }
        else:
            doc.prediction_status = 'Error'
            doc.save()
            frappe.db.commit()
            
            return {
                'success': False,
                'message': result.get('error', 'Prediction failed')
            }
            
    except Exception as e:
        frappe.logger().error(f"API prediction error: {str(e)}")
        return {
            'success': False,
            'message': str(e)
        }

def create_prediction_record(assessment_doc, prediction_result):
    """Create a separate prediction record for tracking"""
    try:
        prediction_doc = frappe.get_doc({
            'doctype': 'Care Placement Prediction',
            'patient_assessment': assessment_doc.name,
            'patient_name': assessment_doc.patient_name,
            'prediction_date': prediction_result['prediction_date'],
            'predicted_care_type': prediction_result['prediction'],
            'confidence_score': prediction_result['confidence'] * 100,
            'model_version': prediction_result['model_version'],
            'probabilities': json.dumps(prediction_result['probabilities']),
            'feature_contributions': json.dumps(prediction_result['feature_contributions']),
            'status': 'Active'
        })
        prediction_doc.insert()
        
    except Exception as e:
        frappe.logger().error(f"Failed to create prediction record: {str(e)}")

@frappe.whitelist(allow_guest=True)
def batch_predict(patient_assessments):
    """Batch prediction for multiple patients"""
    try:
        if isinstance(patient_assessments, str):
            patient_assessments = json.loads(patient_assessments)
        
        results = []
        predictor = get_predictor()
        
        for assessment_name in patient_assessments:
            result = predict_care_placement(assessment_name)
            results.append({
                'assessment': assessment_name,
                'result': result
            })
        
        return {
            'success': True,
            'message': f'Batch prediction completed for {len(results)} patients',
            'results': results
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': str(e)
        }

@frappe.whitelist(allow_guest=True)
def get_model_info():
    """Get information about the loaded ML model"""
    try:
        predictor = get_predictor()

        if not predictor.model_loaded:
            return {
                'success': False,
                'message': 'Models not loaded'
            }

        return {
            'success': True,
            'model_info': {
                'model_type': type(predictor.model).__name__,
                'feature_count': len(predictor.feature_names),
                'classes': list(predictor.label_encoder.classes_),
                'model_loaded': predictor.model_loaded,
                'version': '1.0.0'
            }
        }

    except Exception as e:
        return {
            'success': False,
            'message': str(e)
        }

@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def predict_web(use_deepseek=False):
    """Web endpoint for direct ML predictions from the index page"""
    try:
        # Log request details for debugging
        frappe.logger().info(f"=== Starting predict_web ===")
        frappe.logger().info(f"Request method: {frappe.request.method}")
        frappe.logger().info(f"Content type: {frappe.request.content_type}")
        frappe.logger().info(f"use_deepseek parameter: {use_deepseek}")
        frappe.logger().info(f"form_dict: {frappe.form_dict}")

        # Get data from request - handle both GET and POST
        form_data = frappe.form_dict

        # If it's a POST request with JSON, try to parse it
        if frappe.request.method == 'POST' and frappe.request.content_type and 'application/json' in frappe.request.content_type:
            try:
                raw_data = frappe.request.get_data()
                if raw_data:
                    json_data = json.loads(raw_data)
                    form_data.update(json_data)
            except Exception as e:
                frappe.logger().error(f"Error parsing JSON data: {str(e)}")
                pass  # Fall back to form_dict

        frappe.logger().info(f"Parsed form data: {form_data}")

        # Validate required fields
        required_fields = [
            'age', 'gender', 'mmse_score', 'moca_score', 'adl_score', 'iadl_score',
            'mobility', 'fall_risk', 'gds_score', 'social_support', 'living_situation',
            'primary_diagnosis', 'comorbidities'
        ]

        missing_fields = []
        for field in required_fields:
            if field not in form_data or form_data[field] == '' or form_data[field] is None:
                missing_fields.append(field)

        if missing_fields:
            error_msg = f"Missing required fields: {', '.join(missing_fields)}"
            frappe.logger().error(error_msg)
            return {
                'success': False,
                'error': error_msg
            }

        # Convert form data to appropriate types
        patient_data = {
            'age': int(form_data.get('age', 0)),
            'gender': form_data.get('gender', ''),
            'mmse_score': int(form_data.get('mmse_score', 0)),
            'moca_score': int(form_data.get('moca_score', 0)),
            'adl_score': int(form_data.get('adl_score', 0)),
            'iadl_score': int(form_data.get('iadl_score', 0)),
            'mobility': form_data.get('mobility', ''),
            'fall_risk': form_data.get('fall_risk', ''),
            'gds_score': int(form_data.get('gds_score', 0)),
            'social_support': form_data.get('social_support', ''),
            'living_situation': form_data.get('living_situation', ''),
            'primary_diagnosis': form_data.get('primary_diagnosis', ''),
            'comorbidities': int(form_data.get('comorbidities', 0))
        }

        # Log the patient data being used for prediction
        frappe.logger().info(f"Patient data for prediction: {patient_data}")

        # Get the predictor instance
        predictor = get_predictor()
        
        # Check if we should use DeepSeek
        use_deepseek_flag = use_deepseek
        if isinstance(use_deepseek, str):
            use_deepseek_flag = use_deepseek.lower() == 'true'
            
        frappe.logger().info(f"Using DeepSeek: {use_deepseek_flag}")
        
        # Make prediction
        if use_deepseek_flag:
            frappe.logger().info("Attempting DeepSeek prediction...")
            try:
                deepseek_service = DeepSeekService()
                if deepseek_service.is_configured():
                    frappe.logger().info("DeepSeek service is configured, making prediction...")
                    result = deepseek_service.predict_care_placement(patient_data)
                    if result['success']:
                        frappe.logger().info("DeepSeek prediction successful")
                        return result
                    else:
                        frappe.logger().warning(f"DeepSeek prediction failed: {result.get('error', 'Unknown error')}")
                        if not deepseek_service.fallback_to_ml:
                            return result
                        frappe.logger().info("Falling back to ML prediction")
                else:
                    frappe.logger().warning("DeepSeek is not properly configured")
            except Exception as e:
                frappe.logger().error(f"Error in DeepSeek prediction: {str(e)}", exc_info=True)
                if not deepseek_service.fallback_to_ml:
                    return {
                        'success': False,
                        'error': f"DeepSeek prediction error: {str(e)}"
                    }
                frappe.logger().info("Falling back to ML prediction due to error")
        
        # If we get here, either DeepSeek is not enabled or it failed and we're falling back
        frappe.logger().info("Using standard ML prediction")
        result = predictor.predict_care_placement(patient_data)
        frappe.logger().info("Standard ML prediction completed")
        return result

    except Exception as e:
        frappe.logger().error(f"Error in predict_web: {str(e)}", exc_info=True)
        return {
            'success': False,
            'error': str(e)
        }

@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def predict_web_both_models(age=None, gender=None, mmse_score=None, moca_score=None, 
                          adl_score=None, iadl_score=None, mobility=None, fall_risk=None, 
                          gds_score=None, social_support=None, living_situation=None,
                          primary_diagnosis=None, comorbidities=None, **kwargs):
    """Web API endpoint for predictions with DeepSeek and 100K record model"""
    try:
        # Log the start of the function
        frappe.logger().info("=== Starting predict_web_both_models (DeepSeek only) ===")
        
        # Log request method and headers
        frappe.logger().info(f"Request method: {frappe.request.method}")
        frappe.logger().info(f"Request headers: {dict(frappe.request.headers)}")
        
        # Get data from request
        form_data = frappe.form_dict
        if frappe.request.method == 'GET':
            form_data = frappe.request.args.to_dict()
            
        # Log form data
        frappe.logger().info(f"Form data: {form_data}")
        frappe.logger().info(f"Request args: {frappe.request.args.to_dict()}")
        frappe.logger().info(f"Request JSON: {frappe.request.get_json(silent=True) or 'No JSON data'}")
        
        # Get parameters from form data
        age = form_data.get('age', age)
        gender = form_data.get('gender', gender)
        mmse_score = form_data.get('mmse_score', mmse_score)
        moca_score = form_data.get('moca_score', moca_score)
        adl_score = form_data.get('adl_score', adl_score)
        iadl_score = form_data.get('iadl_score', iadl_score)
        mobility = form_data.get('mobility', mobility)
        fall_risk = form_data.get('fall_risk', fall_risk)
        gds_score = form_data.get('gds_score', gds_score)
        social_support = form_data.get('social_support', social_support)
        living_situation = form_data.get('living_situation', living_situation)
        primary_diagnosis = form_data.get('primary_diagnosis', primary_diagnosis)
        comorbidities = form_data.get('comorbidities', comorbidities)
        
        # Log the parameters being used
        frappe.logger().info(f"Using parameters: age={age}, gender={gender}, primary_diagnosis={primary_diagnosis}")
        
        # Prepare patient data
        patient_data = frappe._dict({
            'age': age,
            'gender': gender,
            'mmse_score': mmse_score,
            'moca_score': moca_score,
            'adl_score': adl_score,
            'iadl_score': iadl_score,
            'mobility': mobility,
            'fall_risk': fall_risk,
            'gds_score': gds_score,
            'social_support': social_support,
            'living_situation': living_situation,
            'primary_diagnosis': primary_diagnosis,
            'comorbidities': comorbidities,
            'use_deepseek': 'true'  # Always use DeepSeek
        })
        
        # Get prediction using DeepSeek and 100K model
        predictor = MLPredictor()
        predictor.load_models("v1")  # Load 100K record model
        
        if not predictor.model_loaded:
            return {
                'success': False,
                'error': 'Enhanced model (100K records) not loaded'
            }
        
        # Make prediction with DeepSeek
        deepseek_result = predictor.predict_care_placement_with_deepseek(patient_data, use_deepseek=True)
        
        # Check if DeepSeek was actually used or if it fell back to ML
        deepseek_used = deepseek_result.get('model_version', '').startswith('3.0.0-deepseek')
        
        # Get ML prediction only if DeepSeek was not used or if we're in debug mode
        ml_result = None
        if not deepseek_used:
            frappe.logger().info("DeepSeek not used, falling back to ML prediction")
            ml_result = predictor.predict_care_placement(patient_data)
            if not isinstance(ml_result, dict):
                ml_result = {'prediction': str(ml_result), 'success': True}
            ml_result['model_version'] = '1.0.0'
            ml_result['used_deepseek'] = False
            ml_result['debug_note'] = 'This prediction is from the local ML model (DeepSeek fallback)'
        else:
            # DeepSeek was used, still get ML prediction for comparison
            ml_result = predictor.predict_care_placement(patient_data)
            if not isinstance(ml_result, dict):
                ml_result = {'prediction': str(ml_result), 'success': True}
            ml_result['model_version'] = '1.0.0'
            ml_result['used_deepseek'] = False
            ml_result['debug_note'] = 'This prediction is from the local ML model (for comparison)'
        
        # Add model version info to DeepSeek result
        if deepseek_used:
            deepseek_result['model_version'] = '3.0.0-deepseek'
            deepseek_result['used_deepseek'] = True
            deepseek_result['debug_note'] = 'This prediction is from the AI-Powered DeepSeek model'
        
        # If DeepSeek was not used (fell back to ML), return only ML result
        if not deepseek_result.get('used_deepseek', False):
            frappe.logger().warning(f"DeepSeek not used, falling back to ML: {deepseek_result.get('error', 'DeepSeek not available')}")
            return {
                'success': True,
                'predictions': {
                    'ml': {
                        'version': '1.0.0',
                        'display_name': 'Enhanced Model (100K records)',
                        'result': ml_result
                    }
                },
                'settings': {
                    'display_mode': 'single',
                    'primary_model': 'ml',
                    'enable_comparison': False,
                    'model_names': {
                        'ml': 'Enhanced Model (100K records)'
                    }
                }
            }
        
        # Return both results for comparison
        return {
            'success': True,
            'predictions': {
                'deepseek': {
                    'version': '3.0.0',
                    'display_name': 'AI-Powered DeepSeek',
                    'result': deepseek_result
                },
                'ml': {
                    'version': '1.0.0',
                    'display_name': 'Enhanced Model (100K records)',
                    'result': ml_result
                }
            },
            'settings': {
                'display_mode': 'compare',
                'primary_model': 'deepseek',
                'enable_comparison': True,
                'model_names': {
                    'deepseek': 'AI-Powered DeepSeek',
                    'ml': 'Enhanced Model (100K records)'
                }
            }
        }

    except Exception as e:
        frappe.logger().error(f"Error in predict_web_both_models: {str(e)}", exc_info=True)
        return {
            'success': False,
            'error': str(e)
        }

@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def test_api():
    """Simple test endpoint to verify API connectivity"""
    return {
        'success': True,
        'message': 'API is working!',
        'timestamp': now_datetime().isoformat(),
        'method': frappe.request.method,
        'form_data': dict(frappe.form_dict),
        'user': frappe.session.user,
        'is_logged_in': frappe.session.user != 'Guest'
    }

@frappe.whitelist(allow_guest=True)
def debug_models():
    """Debug endpoint to check model loading status"""
    try:
        predictor = get_predictor()
        app_path = frappe.get_app_path("care_placement")
        model_path = os.path.join(app_path, "care_placement", "models", "best_model.pkl")

        return {
            'success': True,
            'model_loaded': predictor.model_loaded,
            'app_path': app_path,
            'model_path': model_path,
            'model_file_exists': os.path.exists(model_path),
            'models_dir_exists': os.path.exists(os.path.dirname(model_path)),
            'models_dir_contents': os.listdir(os.path.dirname(model_path)) if os.path.exists(os.path.dirname(model_path)) else [],
            'current_working_dir': os.getcwd()
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

@frappe.whitelist(allow_guest=True, methods=["POST"])
def predict_with_deepseek():
    """Enhanced prediction endpoint with DeepSeek"""
    try:
        # Handle both form_dict and request.form
        if hasattr(frappe, 'form_dict') and frappe.form_dict:
            form_data = frappe.form_dict
        else:
            # Fallback to request handling
            import frappe.utils
            form_data = frappe.local.form_dict
        
        # Validate required fields
        required_fields = ['age', 'gender', 'mmse_score', 'moca_score', 'adl_score', 
                          'iadl_score', 'mobility', 'fall_risk', 'gds_score', 
                          'social_support', 'living_situation', 'primary_diagnosis', 'comorbidities']
        
        missing_fields = [field for field in required_fields if not form_data.get(field)]
        if missing_fields:
            return {
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }
        
        # Safely convert form data
        try:
            patient_data = {
                'age': int(form_data.get('age')),
                'gender': str(form_data.get('gender')),
                'mmse_score': int(form_data.get('mmse_score')),
                'moca_score': int(form_data.get('moca_score')),
                'adl_score': int(form_data.get('adl_score')),
                'iadl_score': int(form_data.get('iadl_score')),
                'mobility': str(form_data.get('mobility')),
                'fall_risk': str(form_data.get('fall_risk')),
                'gds_score': int(form_data.get('gds_score')),
                'social_support': str(form_data.get('social_support')),
                'living_situation': str(form_data.get('living_situation')),
                'primary_diagnosis': str(form_data.get('primary_diagnosis')),
                'comorbidities': int(form_data.get('comorbidities'))
            }
        except (ValueError, TypeError) as e:
            return {
                'success': False,
                'error': f'Invalid data format: {str(e)}'
            }
        
        # Use enhanced prediction with DeepSeek
        predictor = MLPredictor()
        result = predictor.predict_care_placement_with_deepseek(patient_data, use_deepseek=True)
        
        return result
        
    except Exception as e:
        frappe.logger().error(f"Prediction API error: {str(e)}")
        import traceback
        frappe.logger().error(f"Traceback: {traceback.format_exc()}")
        return {
            'success': False,
            'error': f'API error: {str(e)}'
        }
        
@frappe.whitelist()
def predict_original_model_only(age, gender, mmse_score, moca_score, adl_score, iadl_score,
                               mobility, fall_risk, gds_score, social_support, living_situation,
                               primary_diagnosis, comorbidities):
    """API endpoint for original model predictions (logged-in users only)"""
    try:
        # Check if user is logged in
        if frappe.session.user == 'Guest':
            return {
                'success': False,
                'error': 'Authentication required. Please log in to access the original model.'
            }
        
        # Prepare data
        patient_data = {
            'age': int(age),
            'gender': gender,
            'mmse_score': int(mmse_score),
            'moca_score': int(moca_score),
            'adl_score': int(adl_score),
            'iadl_score': int(iadl_score),
            'mobility': mobility,
            'fall_risk': fall_risk,
            'gds_score': int(gds_score),
            'social_support': social_support,
            'living_situation': living_situation,
            'primary_diagnosis': primary_diagnosis,
            'comorbidities': int(comorbidities)
        }

        # Get prediction from original model only
        predictor_original = MLPredictor()
        predictor_original.load_models("original")

        if not predictor_original.model_loaded:
            return {
                'success': False,
                'error': 'Original model not available'
            }

        result_original = predictor_original.predict_care_placement(patient_data)
        
        if not result_original['success']:
            return {
                'success': False,
                'error': result_original.get('error', 'Prediction failed')
            }

        # Add version info to result
        result_original['model_version'] = '1.0.0'
        
        return {
            'success': True,
            'prediction': result_original['prediction'],
            'confidence': result_original['confidence'],
            'probabilities': result_original['probabilities'],
            'feature_contributions': result_original.get('feature_contributions', []),
            'model_version': result_original['model_version'],
            'model_name': 'Original Model (15K records)',
            'prediction_date': result_original['prediction_date'].isoformat() if result_original.get('prediction_date') else now_datetime().isoformat()
        }

    except Exception as e:
        frappe.logger().error(f"Original model prediction error: {str(e)}")
        return {
            'success': False,
            'error': str(e)
        }
