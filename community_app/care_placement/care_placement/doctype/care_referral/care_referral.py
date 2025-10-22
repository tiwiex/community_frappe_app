import frappe
from frappe.model.document import Document
import json
from datetime import datetime

class CareReferral(Document):
    def before_insert(self):
        """Set default values before inserting"""
        if not self.referral_date:
            self.referral_date = frappe.utils.now()
        
        if not self.referred_by:
            self.referred_by = frappe.session.user
        
        if not self.status:
            self.status = "Pending"
        
        # Auto-populate care home name
        if self.care_home:
            care_home_doc = frappe.get_doc("Care Home", self.care_home)
            self.care_home_name = care_home_doc.care_home_name

    def after_insert(self):
        """Send notification email to care home after referral is created"""
        try:
            self.send_referral_notification()
            self.status = "Sent"
            self.save()
        except Exception as e:
            frappe.logger().error(f"Error sending referral notification: {str(e)}")

    def send_referral_notification(self):
        """Send email notification to care home about new referral"""
        try:
            # Get care home details
            care_home = frappe.get_doc("Care Home", self.care_home)
            
            # Prepare email content
            subject = f"New Patient Referral - {self.patient_name}"
            
            # Create assessment summary
            assessment_summary = ""
            if self.assessment_data:
                try:
                    assessment_info = json.loads(self.assessment_data) if isinstance(self.assessment_data, str) else self.assessment_data
                    assessment_summary = f"""
                    <h3>Assessment Summary</h3>
                    <ul>
                        <li><strong>Care Level:</strong> {self.care_level_needed}</li>
                        <li><strong>Primary Diagnosis:</strong> {self.primary_diagnosis}</li>
                        <li><strong>Age:</strong> {self.patient_age}</li>
                        <li><strong>Gender:</strong> {self.patient_gender}</li>
                        <li><strong>Mobility:</strong> {self.mobility_requirements}</li>
                    </ul>
                    """
                except:
                    assessment_summary = f"<p><strong>Care Level Needed:</strong> {self.care_level_needed}</p>"
            
            message = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background: #2196F3; color: white; padding: 20px; border-radius: 10px 10px 0 0;">
                    <h2 style="margin: 0;">New Patient Referral</h2>
                    <p style="margin: 5px 0 0 0; opacity: 0.9;">CareDecision Pro Referral System</p>
                </div>
                
                <div style="background: white; padding: 20px; border: 1px solid #ddd; border-radius: 0 0 10px 10px;">
                    <h3>Patient Information</h3>
                    <ul>
                        <li><strong>Name:</strong> {self.patient_name}</li>
                        <li><strong>Age:</strong> {self.patient_age or 'Not specified'}</li>
                        <li><strong>Gender:</strong> {self.patient_gender or 'Not specified'}</li>
                        <li><strong>Location:</strong> {self.patient_city or ''}, {self.patient_state or ''} {self.patient_zip_code or ''}</li>
                        <li><strong>Distance from your facility:</strong> {self.distance_miles} miles</li>
                    </ul>
                    
                    {assessment_summary}
                    
                    <h3>Contact Information</h3>
                    <ul>
                        <li><strong>Emergency Contact:</strong> {self.emergency_contact_name or 'Not provided'}</li>
                        <li><strong>Contact Phone:</strong> {self.emergency_contact_phone or 'Not provided'}</li>
                        <li><strong>Relationship:</strong> {self.emergency_contact_relationship or 'Not specified'}</li>
                        <li><strong>Preferred Contact Method:</strong> {self.preferred_contact_method or 'Any'}</li>
                        <li><strong>Timeline Needed:</strong> {self.timeline_needed or 'Not specified'}</li>
                    </ul>
                    
                    <h3>Medical Information</h3>
                    <ul>
                        <li><strong>Primary Diagnosis:</strong> {self.primary_diagnosis or 'Not specified'}</li>
                        <li><strong>Special Needs:</strong> {self.special_needs or 'None specified'}</li>
                        <li><strong>Mobility Requirements:</strong> {self.mobility_requirements or 'Not specified'}</li>
                        <li><strong>Insurance:</strong> {self.insurance_type or 'Not specified'}</li>
                        <li><strong>Budget Range:</strong> {self.budget_range or 'Not specified'}</li>
                    </ul>
                    
                    {f'<h3>Additional Notes</h3><p>{self.medical_notes}</p>' if self.medical_notes else ''}
                    
                    <div style="background: #f5f5f5; padding: 15px; border-radius: 8px; margin-top: 20px;">
                        <h4 style="margin: 0 0 10px 0;">Next Steps</h4>
                        <p style="margin: 0;">Please review this referral and respond through our portal or contact the family directly. 
                        You can update the referral status by logging into your care home portal.</p>
                    </div>
                    
                    <div style="text-align: center; margin-top: 20px; padding-top: 20px; border-top: 1px solid #ddd;">
                        <p style="color: #666; font-size: 0.9em;">
                            Referral ID: {self.name}<br>
                            Generated on: {frappe.utils.format_datetime(self.referral_date)}
                        </p>
                    </div>
                </div>
            </div>
            """
            
            # Send email
            frappe.sendmail(
                recipients=[care_home.email],
                subject=subject,
                message=message,
                header=["New Patient Referral", "green"]
            )
            
            frappe.logger().info(f"Referral notification sent to {care_home.email} for patient {self.patient_name}")
            
        except Exception as e:
            frappe.logger().error(f"Error sending referral notification: {str(e)}")
            raise

@frappe.whitelist()
def create_referral(patient_id, assessment_id, care_home_id, additional_info=None):
    """Create a new care referral"""
    try:
        # Validate required parameters
        if not patient_id or not assessment_id or not care_home_id:
            return {
                'success': False,
                'message': 'Missing required parameters: patient_id, assessment_id, or care_home_id'
            }
        
        # Get patient details
        patient = frappe.get_doc("Care Patient Profile", patient_id)
        assessment = frappe.get_doc("Patient Assessment", assessment_id)
        care_home = frappe.get_doc("Care Home", care_home_id)
        
        # Parse additional info if provided
        additional_data = {}
        if additional_info:
            try:
                additional_data = json.loads(additional_info) if isinstance(additional_info, str) else additional_info
            except:
                additional_data = {}
        
        # Create referral document
        referral = frappe.new_doc("Care Referral")
        
        # Basic information
        referral.patient_name = patient.patient_name
        referral.patient_id = patient_id
        referral.assessment_id = assessment_id
        referral.care_home = care_home_id
        referral.care_home_name = care_home.care_home_name
        referral.referred_by = frappe.session.user
        referral.status = "Pending"
        
        # Patient details
        referral.patient_age = getattr(patient, 'age', None) or additional_data.get('age')
        referral.patient_gender = getattr(patient, 'gender', None) or additional_data.get('gender')
        
        # Fix care level formatting (replace underscores with spaces)
        care_level = assessment.predicted_care_type
        if care_level:
            care_level = care_level.replace('_', ' ')
        referral.care_level_needed = care_level
        
        referral.primary_diagnosis = getattr(patient, 'primary_diagnosis', None) or additional_data.get('primary_diagnosis')
        
        # Address information
        referral.patient_address = getattr(patient, 'address', None) or additional_data.get('address')
        referral.patient_city = getattr(patient, 'city', None) or additional_data.get('city')
        referral.patient_state = getattr(patient, 'state', None) or additional_data.get('state')
        referral.patient_zip_code = getattr(patient, 'zip_code', None) or additional_data.get('zip_code')
        
        # Contact information from additional_data
        referral.emergency_contact_name = additional_data.get('emergency_contact_name')
        referral.emergency_contact_phone = additional_data.get('emergency_contact_phone')
        referral.emergency_contact_relationship = additional_data.get('emergency_contact_relationship')
        referral.preferred_contact_method = additional_data.get('preferred_contact_method', 'Any')
        referral.preferred_contact_time = additional_data.get('preferred_contact_time', 'Any Time')
        referral.timeline_needed = additional_data.get('timeline_needed', 'Exploring options')
        
        # Medical information
        referral.medical_notes = additional_data.get('medical_notes')
        referral.special_needs = additional_data.get('special_needs')
        referral.mobility_requirements = additional_data.get('mobility_requirements')
        referral.insurance_type = additional_data.get('insurance_type')
        referral.insurance_details = additional_data.get('insurance_details')
        referral.budget_range = additional_data.get('budget_range')
        
        # Priority based on timeline
        timeline_priority_map = {
            "Immediately": "Urgent",
            "Within 1 week": "High",
            "Within 1 month": "Medium",
            "Within 3 months": "Low",
            "Exploring options": "Low"
        }
        referral.priority = timeline_priority_map.get(referral.timeline_needed, "Medium")
        
        # System information
        referral.assessment_data = json.dumps({
            'assessment_id': assessment_id,
            'predicted_care_type': assessment.predicted_care_type,
            'prediction_confidence': getattr(assessment, 'prediction_confidence', None),
            'mmse_score': getattr(assessment, 'mmse_score', None),
            'moca_score': getattr(assessment, 'moca_score', None),
            'gds_score': getattr(assessment, 'gds_score', None)
        })
        
        # Calculate recommendation score and distance (this would come from the recommendation API)
        referral.recommendation_score = additional_data.get('recommendation_score', 0.0)
        referral.distance_miles = additional_data.get('distance_miles', 0.0)
        
        # Insert the referral
        referral.insert()
        frappe.db.commit()
        
        return {
            'success': True,
            'message': 'Referral created successfully',
            'referral_id': referral.name
        }
        
    except Exception as e:
        frappe.db.rollback()
        frappe.logger().error(f"Error creating referral: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to create referral: {str(e)}'
        }

@frappe.whitelist()
def get_user_referrals():
    """Get all referrals for the current user"""
    try:
        if frappe.session.user == "Guest":
            return {'success': False, 'message': 'Please log in to view referrals'}
        
        referrals = frappe.get_all("Care Referral",
            filters={"referred_by": frappe.session.user},
            fields=["name", "patient_name", "care_home_name", "status", "referral_date", 
                   "response_status", "response_date", "timeline_needed", "priority"],
            order_by="referral_date desc"
        )
        
        return {
            'success': True,
            'message': {
                'referrals': referrals,
                'total_referrals': len(referrals)
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error getting user referrals: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to load referrals: {str(e)}'
        }

@frappe.whitelist()
def update_referral_status(referral_id, status, response_notes=None):
    """Update referral status (typically called by care homes)"""
    try:
        referral = frappe.get_doc("Care Referral", referral_id)
        
        referral.response_status = status
        referral.response_date = frappe.utils.now()
        
        if response_notes:
            referral.response_notes = response_notes
        
        # Update main status based on response
        status_mapping = {
            "Interested": "Under Review",
            "Not Available": "Declined", 
            "Waitlisted": "Waitlisted",
            "Requesting Tour": "Under Review",
            "Need More Information": "Under Review",
            "Declined": "Declined"
        }
        
        if status in status_mapping:
            referral.status = status_mapping[status]
        
        referral.save()
        frappe.db.commit()
        
        # Send notification to the user who made the referral
        send_response_notification(referral)
        
        return {
            'success': True,
            'message': 'Referral status updated successfully'
        }
        
    except Exception as e:
        frappe.db.rollback()
        frappe.logger().error(f"Error updating referral status: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to update referral: {str(e)}'
        }

def send_response_notification(referral):
    """Send notification to user when care home responds"""
    try:
        # Get user email
        user_email = frappe.db.get_value("User", referral.referred_by, "email")
        
        if not user_email:
            return
        
        subject = f"Care Home Response - {referral.care_home_name}"
        
        message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: #4CAF50; color: white; padding: 20px; border-radius: 10px 10px 0 0;">
                <h2 style="margin: 0;">Care Home Response Received</h2>
                <p style="margin: 5px 0 0 0; opacity: 0.9;">Referral Update for {referral.patient_name}</p>
            </div>
            
            <div style="background: white; padding: 20px; border: 1px solid #ddd; border-radius: 0 0 10px 10px;">
                <h3>Response Details</h3>
                <ul>
                    <li><strong>Care Home:</strong> {referral.care_home_name}</li>
                    <li><strong>Response:</strong> {referral.response_status}</li>
                    <li><strong>Response Date:</strong> {frappe.utils.format_datetime(referral.response_date)}</li>
                </ul>
                
                {f'<h4>Notes from Care Home</h4><p>{referral.response_notes}</p>' if referral.response_notes else ''}
                
                {f'<h4>Next Steps</h4><p>{referral.next_steps}</p>' if referral.next_steps else ''}
                
                <div style="background: #f5f5f5; padding: 15px; border-radius: 8px; margin-top: 20px;">
                    <p style="margin: 0;"><strong>What's Next?</strong></p>
                    <p style="margin: 5px 0 0 0;">Log into your dashboard to view all referral updates and take next steps.</p>
                </div>
                
                <div style="text-align: center; margin-top: 20px; padding-top: 20px; border-top: 1px solid #ddd;">
                    <p style="color: #666; font-size: 0.9em;">
                        Referral ID: {referral.name}<br>
                        Original referral date: {frappe.utils.format_datetime(referral.referral_date)}
                    </p>
                </div>
            </div>
        </div>
        """
        
        frappe.sendmail(
            recipients=[user_email],
            subject=subject,
            message=message,
            header=["Care Home Response", "green"]
        )
        
    except Exception as e:
        frappe.logger().error(f"Error sending response notification: {str(e)}") 