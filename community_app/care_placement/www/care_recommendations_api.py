import frappe
import json
from frappe import _

@frappe.whitelist()
def get_care_recommendations(assessment_id=None, patient_id=None, radius_miles=25, max_results=10):
    """
    Get care home recommendations based on patient assessment and location
    """
    try:
        frappe.local.flags.ignore_csrf = True
        
        # Get patient information
        if patient_id:
            patient = frappe.get_doc("Care Patient Profile", patient_id)
        elif assessment_id:
            assessment = frappe.get_doc("Patient Assessment", assessment_id)
            patient_name = assessment.patient_name
            patient = frappe.get_all("Care Patient Profile", 
                                   filters={"patient_name": patient_name, "user": frappe.session.user},
                                   limit=1)
            if patient:
                patient = frappe.get_doc("Care Patient Profile", patient[0].name)
            else:
                return {
                    'success': False,
                    'message': 'Patient not found'
                }
        else:
            return {
                'success': False,
                'message': 'Either assessment_id or patient_id is required'
            }
        
        # Get patient's ZIP code
        patient_zip = patient.zip_code
        if not patient_zip:
            return {
                'success': False,
                'message': 'Patient ZIP code is required for location-based recommendations'
            }
        
        # Get recommended care level from assessment
        recommended_care_level = None
        if assessment_id:
            assessment = frappe.get_doc("Patient Assessment", assessment_id)
            recommended_care_level = assessment.predicted_care_type
        
        # If no assessment provided, use patient's current care level
        if not recommended_care_level:
            recommended_care_level = patient.care_level
        
        # Get nearby care homes
        from care_placement.care_placement.doctype.care_home.care_home import get_nearby_care_homes
        
        nearby_result = get_nearby_care_homes(
            patient_zip_code=patient_zip,
            radius_miles=radius_miles,
            care_level=recommended_care_level,
            max_results=max_results
        )
        
        if not nearby_result['success']:
            return nearby_result
        
        care_homes = nearby_result['message']['care_homes']
        
        # Enhance recommendations with additional scoring
        enhanced_recommendations = []
        for care_home in care_homes:
            score = calculate_recommendation_score(care_home, patient, assessment_id)
            care_home['recommendation_score'] = score
            enhanced_recommendations.append(care_home)
        
        # Sort by recommendation score
        enhanced_recommendations.sort(key=lambda x: x['recommendation_score'], reverse=True)
        
        return {
            'success': True,
            'message': {
                'recommendations': enhanced_recommendations,
                'patient_info': {
                    'name': patient.patient_name,
                    'zip_code': patient.zip_code,
                    'city': patient.city,
                    'state': patient.state,
                    'recommended_care_level': recommended_care_level
                },
                'search_radius': radius_miles,
                'total_found': len(enhanced_recommendations)
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error getting care recommendations: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to get care recommendations: {str(e)}'
        }

def calculate_recommendation_score(care_home, patient, assessment_id=None):
    """
    Calculate a recommendation score for a care home based on various factors
    """
    score = 0
    
    # Base score for matching care level using checkbox fields
    facility_types = []
    if care_home.get('assisted_living'):
        facility_types.append("Assisted Living")
    if care_home.get('memory_care'):
        facility_types.append("Memory Care")
    if care_home.get('skilled_nursing'):
        facility_types.append("Skilled Nursing")
    if care_home.get('independent_living'):
        facility_types.append("Independent Living")
    if care_home.get('home_care'):
        facility_types.append("Home Care")
    if care_home.get('continuing_care'):
        facility_types.append("Continuing Care Retirement Community")
    if care_home.get('residential_care'):
        facility_types.append("Residential Care Home")
    
    # Check if patient's care level matches any of the facility types
    if patient.care_level in facility_types:
        score += 30
    elif any(level in facility_types for level in ['Assisted Living', 'Memory Care', 'Skilled Nursing']):
        score += 20
    
    # Distance score (closer is better)
    distance = care_home.get('distance_miles', 0)
    if distance <= 5:
        score += 25
    elif distance <= 10:
        score += 20
    elif distance <= 15:
        score += 15
    elif distance <= 25:
        score += 10
    
    # Rating score
    rating = care_home.get('rating', 0)
    if rating >= 4.5:
        score += 20
    elif rating >= 4.0:
        score += 15
    elif rating >= 3.5:
        score += 10
    elif rating >= 3.0:
        score += 5
    
    # Availability score
    availability = care_home.get('availability', '0%')
    if availability == '100%':
        score += 15
    elif availability == 'Unknown':
        score += 5
    else:
        try:
            avail_pct = int(availability.replace('%', ''))
            if avail_pct >= 50:
                score += 10
            elif avail_pct >= 25:
                score += 5
        except:
            pass
    
    # Specialized services score (if patient has specific needs)
    if assessment_id:
        assessment = frappe.get_doc("Patient Assessment", assessment_id)
        
        # Check for dementia/Alzheimer's
        if assessment.primary_diagnosis and 'dementia' in assessment.primary_diagnosis.lower():
            if care_home.get('specialized_services') and 'Dementia Care' in care_home['specialized_services']:
                score += 10
        
        # Check for mobility issues
        if assessment.mobility_score and assessment.mobility_score < 3:
            if care_home.get('specialized_services') and 'Physical Therapy' in care_home['specialized_services']:
                score += 5
    
    # Payment options score
    payment_score = 0
    if care_home.get('accepts_medicare'):
        payment_score += 5
    if care_home.get('accepts_medicaid'):
        payment_score += 5
    if care_home.get('accepts_private_pay'):
        payment_score += 3
    if care_home.get('accepts_insurance'):
        payment_score += 3
    
    score += min(payment_score, 10)  # Cap at 10 points
    
    return score

@frappe.whitelist()
def get_care_home_details_for_recommendation(care_home_id):
    """
    Get detailed care home information for recommendation display
    """
    try:
        from care_placement.care_placement.doctype.care_home.care_home import get_care_home_details
        
        result = get_care_home_details(care_home_id)
        
        if result['success']:
            care_home = result['message']
            
            # Add additional information for recommendations
            care_home['contact_info'] = {
                'phone': care_home.get('phone'),
                'email': care_home.get('email'),
                'website': care_home.get('website'),
                'contact_person': care_home.get('contact_person'),
                'contact_phone': care_home.get('contact_phone'),
                'contact_email': care_home.get('contact_email')
            }
            
            care_home['financial_info'] = {
                'monthly_rate_min': care_home.get('monthly_rate_min'),
                'monthly_rate_max': care_home.get('monthly_rate_max'),
                'payment_options': {
                    'medicare': care_home.get('accepts_medicare'),
                    'medicaid': care_home.get('accepts_medicaid'),
                    'private_pay': care_home.get('accepts_private_pay'),
                    'insurance': care_home.get('accepts_insurance')
                }
            }
        
        return result
        
    except Exception as e:
        frappe.logger().error(f"Error getting care home details: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to get care home details: {str(e)}'
        } 