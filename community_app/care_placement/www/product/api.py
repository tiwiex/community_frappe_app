# -*- coding: utf-8 -*-
"""
Simple API endpoints for the product folder
These are lightweight APIs that don't interfere with existing ml_predictor APIs
"""

import frappe
from frappe import _
import json

@frappe.whitelist(allow_guest=True, methods=["GET"])
def get_recent_assessments(limit=10):
    """
    Get recent assessments for the product dashboard
    
    GET /api/method/care_placement.www.product.api.get_recent_assessments
    
    Parameters:
    - limit: Number of assessments to return (default: 10)
    
    Returns:
    {
        "success": true,
        "data": [
            {
                "name": "PAT-ASS-001",
                "patient_name": "John Doe",
                "assessment_date": "2025-01-20",
                "predicted_care_type": "Assisted Living",
                "prediction_confidence": 87,
                "status": "Completed"
            }
        ]
    }
    """
    try:
        limit = int(limit) if limit else 10
        limit = min(limit, 50)  # Cap at 50 for performance
        
        # Query recent assessments
        assessments = frappe.db.sql("""
            SELECT 
                name,
                patient_name,
                assessment_date,
                predicted_care_type,
                prediction_confidence,
                status,
                assessed_by,
                creation
            FROM `tabPatient Assessment`
            WHERE status = 'Completed'
            ORDER BY creation DESC
            LIMIT %s
        """, (limit,), as_dict=True)
        
        # Format the data
        formatted_assessments = []
        for assessment in assessments:
            formatted_assessments.append({
                'id': assessment.name,
                'patient_name': assessment.patient_name or 'Unknown Patient',
                'assessment_date': str(assessment.assessment_date) if assessment.assessment_date else str(assessment.creation.date()),
                'predicted_care_type': assessment.predicted_care_type or 'Not Predicted',
                'prediction_confidence': assessment.prediction_confidence or 0,
                'status': assessment.status,
                'assessed_by': assessment.assessed_by or 'System',
                'type': 'Professional'  # Default type for now
            })
        
        return {
            'success': True,
            'data': formatted_assessments
        }
        
    except Exception as e:
        frappe.logger().error(f"Error fetching recent assessments: {str(e)}")
        return {
            'success': False,
            'error': 'Failed to fetch assessments',
            'error_code': 'FETCH_ERROR'
        }

@frappe.whitelist(allow_guest=True, methods=["GET"])
def get_assessment_stats():
    """
    Get assessment statistics for the dashboard
    
    GET /api/method/care_placement.www.product.api.get_assessment_stats
    
    Returns:
    {
        "success": true,
        "data": {
            "total_assessments": 247,
            "completed_today": 12,
            "avg_confidence": 89.5,
            "most_common_prediction": "Assisted Living"
        }
    }
    """
    try:
        # Get total assessments
        total_assessments = frappe.db.count('Patient Assessment', {'status': 'Completed'})
        
        # Get assessments completed today
        today = frappe.utils.today()
        completed_today = frappe.db.count('Patient Assessment', {
            'status': 'Completed',
            'assessment_date': today
        })
        
        # Get average confidence
        avg_confidence_result = frappe.db.sql("""
            SELECT AVG(prediction_confidence) as avg_confidence
            FROM `tabPatient Assessment`
            WHERE status = 'Completed' AND prediction_confidence IS NOT NULL
        """, as_dict=True)
        
        avg_confidence = avg_confidence_result[0].avg_confidence if avg_confidence_result and avg_confidence_result[0].avg_confidence else 0
        
        # Get most common prediction
        most_common_result = frappe.db.sql("""
            SELECT predicted_care_type, COUNT(*) as count
            FROM `tabPatient Assessment`
            WHERE status = 'Completed' AND predicted_care_type IS NOT NULL
            GROUP BY predicted_care_type
            ORDER BY count DESC
            LIMIT 1
        """, as_dict=True)
        
        most_common_prediction = most_common_result[0].predicted_care_type if most_common_result else 'N/A'
        
        return {
            'success': True,
            'data': {
                'total_assessments': total_assessments,
                'completed_today': completed_today,
                'avg_confidence': round(float(avg_confidence), 1) if avg_confidence else 0,
                'most_common_prediction': most_common_prediction
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error fetching assessment stats: {str(e)}")
        return {
            'success': False,
            'error': 'Failed to fetch statistics',
            'error_code': 'STATS_ERROR'
        }

@frappe.whitelist(allow_guest=True, methods=["GET"])
def get_assessment_details(assessment_id):
    """
    Get detailed information about a specific assessment
    
    GET /api/method/care_placement.www.product.api.get_assessment_details
    
    Parameters:
    - assessment_id: The assessment document name
    
    Returns:
    {
        "success": true,
        "data": {
            "name": "PAT-ASS-001",
            "patient_name": "John Doe",
            "age": 75,
            "gender": "Male",
            ...
        }
    }
    """
    try:
        if not assessment_id:
            return {
                'success': False,
                'error': 'Assessment ID is required',
                'error_code': 'MISSING_ID'
            }
        
        # Get the assessment document
        assessment = frappe.get_doc('Patient Assessment', assessment_id)
        
        # Format the response
        assessment_data = {
            'name': assessment.name,
            'patient_name': assessment.patient_name,
            'patient_id': assessment.patient_id,
            'age': assessment.age,
            'gender': assessment.gender,
            'assessment_date': str(assessment.assessment_date) if assessment.assessment_date else None,
            'assessed_by': assessment.assessed_by,
            'status': assessment.status,
            'mmse_score': assessment.mmse_score,
            'moca_score': assessment.moca_score,
            'adl_score': assessment.adl_score,
            'iadl_score': assessment.iadl_score,
            'mobility': assessment.mobility,
            'fall_risk': assessment.fall_risk,
            'gds_score': assessment.gds_score,
            'primary_diagnosis': assessment.primary_diagnosis,
            'comorbidities': assessment.comorbidities,
            'predicted_care_type': assessment.predicted_care_type,
            'prediction_confidence': assessment.prediction_confidence,
            'prediction_date': str(assessment.prediction_date) if assessment.prediction_date else None,
            'model_version': assessment.model_version,
            'clinical_notes': assessment.clinical_notes
        }
        
        return {
            'success': True,
            'data': assessment_data
        }
        
    except frappe.DoesNotExistError:
        return {
            'success': False,
            'error': 'Assessment not found',
            'error_code': 'NOT_FOUND'
        }
    except Exception as e:
        frappe.logger().error(f"Error fetching assessment details: {str(e)}")
        return {
            'success': False,
            'error': 'Failed to fetch assessment details',
            'error_code': 'FETCH_ERROR'
        }

@frappe.whitelist(allow_guest=True, methods=["POST"])
def save_assessment():
    """
    Save a new assessment to the database
    
    POST /api/method/care_placement.www.product.api.save_assessment
    
    Request Body:
    {
        "patient_name": "John Doe",
        "age": 75,
        "gender": "Male",
        "mmse_score": 24,
        "moca_score": 22,
        "adl_score": 5,
        "iadl_score": 6,
        "mobility": "Walker",
        "fall_risk": "Medium",
        "gds_score": 8,
        "social_support": "Medium",
        "living_situation": "Alone",
        "primary_diagnosis": "Dementia",
        "comorbidities": 2,
        "predicted_care_type": "Assisted Living",
        "prediction_confidence": 87,
        "model_version": "v1.0"
    }
    
    Returns:
    {
        "success": true,
        "data": {
            "name": "PAT-ASS-001",
            "status": "Completed"
        }
    }
    """
    try:
        frappe.logger().info("=== SAVE ASSESSMENT STARTED ===")
        
        # Store original user before changing permissions
        original_user = frappe.session.user
        frappe.logger().info(f"Original user: {original_user}")
        
        # Set permissions for guest access
        frappe.local.flags.ignore_csrf = True
        frappe.set_user("Administrator")
        frappe.local.flags.ignore_permissions = True
        
        frappe.logger().info(f"Set user to Administrator and ignored permissions")
        
        # Get data from request
        data = frappe.form_dict
        frappe.logger().info(f"Received data: {data}")
        frappe.logger().info(f"Data type: {type(data)}")
        
        # Handle JSON data if form_dict is empty
        if not data or len(data) == 0:
            try:
                request_body = frappe.request.get_data(as_text=True)
                frappe.logger().info(f"Request body: {request_body}")
                import json
                data = json.loads(request_body)
                frappe.logger().info(f"Parsed JSON data: {data}")
            except Exception as json_error:
                frappe.logger().error(f"Failed to parse JSON: {json_error}")
                return {
                    'success': False,
                    'error': 'Invalid data format',
                    'error_code': 'INVALID_DATA'
                }
        
        frappe.logger().info(f"Final data to save: {data}")
        
        # Create new assessment document
        assessment = frappe.new_doc('Patient Assessment')
        frappe.logger().info("Created new Patient Assessment document")
        
        # Set basic fields
        assessment.patient_name = data.get('patient_name', 'Unknown Patient')
        assessment.age = int(data.get('age', 0))
        assessment.gender = data.get('gender', 'Unknown')
        assessment.assessment_date = frappe.utils.nowdate()
        assessment.assessed_by = original_user if original_user != 'Guest' else 'System'
        assessment.status = 'Completed'
        
        frappe.logger().info(f"Set basic fields - Patient: {assessment.patient_name}, Age: {assessment.age}, Assessed by: {assessment.assessed_by}")
        
        # Set assessment scores
        assessment.mmse_score = int(data.get('mmse_score', 0))
        assessment.moca_score = int(data.get('moca_score', 0))
        assessment.adl_score = int(data.get('adl_score', 0))
        assessment.iadl_score = int(data.get('iadl_score', 0))
        assessment.mobility = data.get('mobility', 'Unknown')
        assessment.fall_risk = data.get('fall_risk', 'Unknown')
        assessment.gds_score = int(data.get('gds_score', 0))
        assessment.social_support = data.get('social_support', 'Unknown')
        assessment.living_situation = data.get('living_situation', 'Unknown')
        assessment.primary_diagnosis = data.get('primary_diagnosis', 'Unknown')
        assessment.comorbidities = int(data.get('comorbidities', 0))
        
        frappe.logger().info("Set assessment scores")
        
        # Set prediction results
        assessment.predicted_care_type = data.get('predicted_care_type', 'Not Predicted')
        assessment.prediction_confidence = float(data.get('prediction_confidence', 0))
        assessment.prediction_date = frappe.utils.now()
        assessment.model_version = data.get('model_version', 'v1.0')
        
        frappe.logger().info(f"Set prediction results - Care Type: {assessment.predicted_care_type}, Confidence: {assessment.prediction_confidence}")
        
        # Save the document
        frappe.logger().info("Attempting to save assessment document...")
        assessment.insert(ignore_permissions=True)
        frappe.logger().info(f"Assessment saved successfully with name: {assessment.name}")
        
        return {
            'success': True,
            'data': {
                'name': assessment.name,
                'status': assessment.status
            }
        }
        
    except Exception as e:
        frappe.logger().error("=== SAVE ASSESSMENT FAILED ===")
        frappe.logger().error(f"Error saving assessment: {str(e)}")
        frappe.logger().error(f"Error type: {type(e).__name__}")
        import traceback
        frappe.logger().error(f"Traceback: {traceback.format_exc()}")
        return {
            'success': False,
            'error': f'Failed to save assessment: {str(e)}',
            'error_code': 'SAVE_ERROR'
        }

@frappe.whitelist(allow_guest=True, methods=["POST"])
def generate_pdf_report():
    """
    Generate a PDF report for an assessment
    
    POST /api/method/care_placement.www.product.api.generate_pdf_report
    
    Request Body:
    {
        "assessment_id": "PA-2025-00001"
    }
    
    Returns:
    {
        "success": true,
        "data": {
            "pdf_url": "/files/assessment_report_PA-2025-00001.pdf"
        }
    }
    """
    try:
        frappe.logger().info("Starting PDF generation...")
        
        # Get data from request
        data = frappe.form_dict
        frappe.logger().info(f"Form data: {data}")
        
        # If it's a POST request with JSON, try to parse it
        if frappe.request.method == 'POST' and frappe.request.content_type and 'application/json' in frappe.request.content_type:
            try:
                raw_data = frappe.request.get_data()
                frappe.logger().info(f"Raw data: {raw_data}")
                if raw_data:
                    json_data = json.loads(raw_data)
                    data.update(json_data)
                    frappe.logger().info(f"Updated data: {data}")
            except Exception as json_error:
                frappe.logger().error(f"JSON parsing error: {str(json_error)}")
                pass  # Fall back to form_dict
        
        assessment_id = data.get('assessment_id')
        frappe.logger().info(f"Assessment ID: {assessment_id}")
        
        if not assessment_id:
            frappe.logger().error("Assessment ID is missing")
            return {
                'success': False,
                'error': 'Assessment ID is required',
                'error_code': 'MISSING_ID'
            }
        
        # Get the assessment document
        frappe.logger().info(f"Fetching assessment document: {assessment_id}")
        assessment = frappe.get_doc('Patient Assessment', assessment_id)
        frappe.logger().info(f"Assessment found: {assessment.name}")
        
        # Log assessment data for debugging
        frappe.logger().info(f"Assessment data: patient_name={assessment.patient_name}, age={assessment.age}, gender={assessment.gender}")
        
        # Generate PDF content
        frappe.logger().info("Generating PDF content...")
        try:
            pdf_content = generate_assessment_pdf_content(assessment)
            frappe.logger().info("PDF content generated successfully")
        except Exception as content_error:
            frappe.logger().error(f"Error generating PDF content: {str(content_error)}")
            raise content_error
        
        # Create PDF file
        pdf_filename = f"assessment_report_{assessment_id}.pdf"
        frappe.logger().info(f"Creating PDF file: {pdf_filename}")
        pdf_file = create_pdf_file(pdf_content, pdf_filename)
        frappe.logger().info(f"PDF file created: {pdf_file.file_url}")
        
        return {
            'success': True,
            'data': {
                'pdf_url': pdf_file.file_url,
                'filename': pdf_filename
            }
        }
        
    except frappe.DoesNotExistError as e:
        frappe.logger().error(f"Assessment not found: {str(e)}")
        return {
            'success': False,
            'error': 'Assessment not found',
            'error_code': 'NOT_FOUND'
        }
    except Exception as e:
        frappe.logger().error(f"Error generating PDF report: {str(e)}")
        frappe.logger().error(f"Exception type: {type(e).__name__}")
        frappe.logger().error(f"Exception details: {str(e)}")
        import traceback
        frappe.logger().error(f"Traceback: {traceback.format_exc()}")
        return {
            'success': False,
            'error': f'Failed to generate PDF report: {str(e)}',
            'error_code': 'PDF_ERROR'
        }

@frappe.whitelist(allow_guest=True, methods=["GET"])
def test_pdf_generation():
    """
    Test endpoint to check if PDF generation is working
    
    GET /api/method/care_placement.www.product.api.test_pdf_generation
    """
    try:
        frappe.logger().info("Testing PDF generation...")
        
        # Test if pdfkit is available
        try:
            import pdfkit
            pdfkit_available = True
            frappe.logger().info("pdfkit is available")
        except ImportError:
            pdfkit_available = False
            frappe.logger().warning("pdfkit is not available")
        
        # Test if we can create a simple PDF
        if pdfkit_available:
            try:
                test_html = "<html><body><h1>Test PDF</h1><p>This is a test PDF generation.</p></body></html>"
                pdf_content = pdfkit.from_string(test_html, False)
                pdf_test_success = True
                frappe.logger().info("PDF generation test successful")
            except Exception as pdf_error:
                pdf_test_success = False
                frappe.logger().error(f"PDF generation test failed: {str(pdf_error)}")
        else:
            pdf_test_success = False
        
        return {
            'success': True,
            'data': {
                'pdfkit_available': pdfkit_available,
                'pdf_test_success': pdf_test_success,
                'message': 'PDF generation test completed'
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Test PDF generation error: {str(e)}")
        return {
            'success': False,
            'error': f'Test failed: {str(e)}',
            'error_code': 'TEST_ERROR'
        }

@frappe.whitelist(allow_guest=True, methods=["GET"])
def test_assessment_access(assessment_id):
    """
    Test endpoint to check if we can access assessment data
    
    GET /api/method/care_placement.www.product.api.test_assessment_access?assessment_id=PA-2025-00001
    """
    try:
        frappe.logger().info(f"Testing assessment access for: {assessment_id}")
        
        if not assessment_id:
            return {
                'success': False,
                'error': 'Assessment ID is required',
                'error_code': 'MISSING_ID'
            }
        
        # Try to get the assessment
        try:
            assessment = frappe.get_doc('Patient Assessment', assessment_id)
            frappe.logger().info(f"Assessment found: {assessment.name}")
            
            # Get basic assessment data
            assessment_data = {
                'name': assessment.name,
                'patient_name': getattr(assessment, 'patient_name', None),
                'age': getattr(assessment, 'age', None),
                'gender': getattr(assessment, 'gender', None),
                'status': getattr(assessment, 'status', None),
                'has_mmse': hasattr(assessment, 'mmse_score'),
                'has_moca': hasattr(assessment, 'moca_score'),
                'has_prediction': hasattr(assessment, 'predicted_care_type')
            }
            
            return {
                'success': True,
                'data': {
                    'assessment_found': True,
                    'assessment_data': assessment_data,
                    'message': 'Assessment access test successful'
                }
            }
            
        except frappe.DoesNotExistError:
            frappe.logger().error(f"Assessment not found: {assessment_id}")
            return {
                'success': False,
                'error': 'Assessment not found',
                'error_code': 'NOT_FOUND'
            }
        
    except Exception as e:
        frappe.logger().error(f"Assessment access test error: {str(e)}")
        import traceback
        frappe.logger().error(f"Traceback: {traceback.format_exc()}")
        return {
            'success': False,
            'error': f'Assessment access test failed: {str(e)}',
            'error_code': 'ACCESS_ERROR'
        }

@frappe.whitelist(allow_guest=True, methods=["GET"])
def test_file_permissions():
    """
    Test endpoint to check file permissions and directory access
    
    GET /api/method/care_placement.www.product.api.test_file_permissions
    """
    try:
        frappe.logger().info("Testing file permissions...")
        
        import os
        from datetime import datetime
        
        # Test directory access
        files_dir = frappe.get_site_path('public', 'files')
        frappe.logger().info(f"Files directory: {files_dir}")
        
        # Check if directory exists
        dir_exists = os.path.exists(files_dir)
        frappe.logger().info(f"Directory exists: {dir_exists}")
        
        # Check if directory is writable
        dir_writable = os.access(files_dir, os.W_OK)
        frappe.logger().info(f"Directory writable: {dir_writable}")
        
        # Try to create a test file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        test_filename = f"test_file_{timestamp}.txt"
        test_file_path = os.path.join(files_dir, test_filename)
        
        try:
            with open(test_file_path, 'w') as f:
                f.write("Test file content")
            
            file_created = True
            frappe.logger().info(f"Test file created: {test_file_path}")
            
            # Clean up test file
            os.remove(test_file_path)
            frappe.logger().info("Test file cleaned up")
            
        except Exception as file_error:
            file_created = False
            frappe.logger().error(f"Test file creation failed: {str(file_error)}")
        
        return {
            'success': True,
            'data': {
                'files_directory': files_dir,
                'directory_exists': dir_exists,
                'directory_writable': dir_writable,
                'test_file_created': file_created,
                'message': 'File permissions test completed'
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"File permissions test error: {str(e)}")
        import traceback
        frappe.logger().error(f"Traceback: {traceback.format_exc()}")
        return {
            'success': False,
            'error': f'File permissions test failed: {str(e)}',
            'error_code': 'PERMISSION_ERROR'
        }

@frappe.whitelist(allow_guest=True, methods=["GET"])
def test_html_generation(assessment_id):
    """
    Test endpoint to check if HTML content generation works
    
    GET /api/method/care_placement.www.product.api.test_html_generation?assessment_id=PA-2025-00001
    """
    try:
        frappe.logger().info(f"Testing HTML generation for: {assessment_id}")
        
        if not assessment_id:
            return {
                'success': False,
                'error': 'Assessment ID is required',
                'error_code': 'MISSING_ID'
            }
        
        # Get the assessment
        assessment = frappe.get_doc('Patient Assessment', assessment_id)
        frappe.logger().info(f"Assessment found: {assessment.name}")
        
        # Try to generate HTML content
        try:
            html_content = generate_assessment_pdf_content(assessment)
            frappe.logger().info("HTML content generated successfully")
            
            # Return a small sample of the HTML
            html_sample = html_content[:500] + "..." if len(html_content) > 500 else html_content
            
            return {
                'success': True,
                'data': {
                    'html_generated': True,
                    'html_length': len(html_content),
                    'html_sample': html_sample,
                    'message': 'HTML generation test successful'
                }
            }
            
        except Exception as html_error:
            frappe.logger().error(f"HTML generation failed: {str(html_error)}")
            import traceback
            frappe.logger().error(f"HTML generation traceback: {traceback.format_exc()}")
            return {
                'success': False,
                'error': f'HTML generation failed: {str(html_error)}',
                'error_code': 'HTML_ERROR'
            }
        
    except Exception as e:
        frappe.logger().error(f"HTML generation test error: {str(e)}")
        import traceback
        frappe.logger().error(f"Traceback: {traceback.format_exc()}")
        return {
            'success': False,
            'error': f'HTML generation test failed: {str(e)}',
            'error_code': 'TEST_ERROR'
        }

@frappe.whitelist(allow_guest=True, methods=["POST"])
def export_anonymous_assessment():
    """Export anonymous assessment to PDF and/or email"""
    # For anonymous users, we need to handle CSRF differently
    if frappe.session.user == 'Guest':
        frappe.local.flags.ignore_csrf = True
    try:
        frappe.logger().info("Starting anonymous assessment export...")
        
        # Get data from request
        data = frappe.form_dict
        frappe.logger().info(f"Form data: {data}")
        
        # Parse assessment_data if it's a string
        assessment_data = data.get('assessment_data', {})
        if isinstance(assessment_data, str):
            try:
                assessment_data = json.loads(assessment_data)
            except:
                assessment_data = {}
        
        # Extract parameters
        export_type = data.get('export_type', 'pdf')
        email_address = data.get('email_address', '')
        session_id = data.get('session_id', '')
        
        frappe.logger().info(f"Export type: {export_type}")
        frappe.logger().info(f"Email address: {email_address}")
        frappe.logger().info(f"Session ID: {session_id}")
        
        # Validate required data
        if not assessment_data:
            return {
                'success': False,
                'error': 'Assessment data is required',
                'error_code': 'MISSING_DATA'
            }
        
        # Validate email if email export is requested
        if export_type in ['email', 'both'] and not email_address:
            return {
                'success': False,
                'error': 'Email address is required for email export',
                'error_code': 'MISSING_EMAIL'
            }
        
        # Create a temporary assessment document for PDF generation
        temp_assessment = create_temp_assessment_doc(assessment_data, session_id)
        
        result = {
            'success': True,
            'data': {
                'message': 'Export completed successfully'
            }
        }
        
        # Generate PDF if requested
        if export_type in ['pdf', 'both']:
            try:
                frappe.logger().info("Generating PDF for anonymous assessment...")
                pdf_content = generate_assessment_pdf_content(temp_assessment)
                from datetime import datetime
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                pdf_filename = f"anonymous_assessment_{session_id}_{timestamp}.pdf"
                pdf_file = create_pdf_file(pdf_content, pdf_filename)
                
                result['data']['pdf_url'] = pdf_file.file_url
                result['data']['pdf_filename'] = pdf_file.file_name
                frappe.logger().info(f"PDF generated: {pdf_file.file_url}")
                
            except Exception as pdf_error:
                frappe.logger().error(f"PDF generation error: {str(pdf_error)}")
                frappe.logger().error(f"PDF error type: {type(pdf_error).__name__}")
                import traceback
                frappe.logger().error(f"PDF error traceback: {traceback.format_exc()}")
                result['data']['pdf_error'] = str(pdf_error)
                result['data']['pdf_failed'] = True
        
        # Send email if requested
        if export_type in ['email', 'both']:
            try:
                frappe.logger().info(f"Sending email to: {email_address}")
                email_sent = send_assessment_email(temp_assessment, email_address, session_id)
                result['data']['email_sent'] = email_sent
                
                if email_sent:
                    frappe.logger().info("Email sent successfully")
                else:
                    frappe.logger().error("Email sending failed")
                    result['data']['email_error'] = "Failed to send email"
                    
            except Exception as email_error:
                frappe.logger().error(f"Email sending error: {str(email_error)}")
                result['data']['email_sent'] = False
                result['data']['email_error'] = str(email_error)
        
        return result
        
    except Exception as e:
        frappe.logger().error(f"Error in anonymous assessment export: {str(e)}")
        import traceback
        frappe.logger().error(f"Traceback: {traceback.format_exc()}")
        return {
            'success': False,
            'error': f'Export failed: {str(e)}',
            'error_code': 'EXPORT_ERROR'
        }

def create_temp_assessment_doc(assessment_data, session_id):
    """Create a temporary assessment document for PDF generation"""
    # Create a simple object with the assessment data
    class TempAssessment:
        def __init__(self, data, session_id):
            self.patient_name = data.get('patient_name', 'Anonymous Patient')
            self.age = data.get('age', 'N/A')
            self.gender = data.get('gender', 'N/A')
            self.assessment_date = frappe.utils.now()
            
            # Get user's full name for better display
            assessed_by_username = data.get('assessed_by', 'Anonymous User')
            if assessed_by_username and assessed_by_username != 'Anonymous User' and assessed_by_username != 'System':
                try:
                    user_doc = frappe.get_doc("User", assessed_by_username)
                    self.assessed_by = user_doc.full_name or user_doc.name
                except:
                    self.assessed_by = assessed_by_username
            else:
                self.assessed_by = assessed_by_username
            
            self.mmse_score = data.get('mmse_score', 'N/A')
            self.moca_score = data.get('moca_score', 'N/A')
            self.adl_score = data.get('adl_score', 'N/A')
            self.iadl_score = data.get('iadl_score', 'N/A')
            self.mobility = data.get('mobility', 'N/A')
            self.fall_risk = data.get('fall_risk', 'N/A')
            self.gds_score = data.get('gds_score', 'N/A')
            self.social_support = data.get('social_support', 'N/A')
            self.living_situation = data.get('living_situation', 'N/A')
            self.primary_diagnosis = data.get('primary_diagnosis', 'N/A')
            self.comorbidities = data.get('comorbidities', 'N/A')
            self.predicted_care_type = data.get('predicted_care_type', 'N/A')
            self.prediction_confidence = data.get('prediction_confidence', 'N/A')
            self.model_version = data.get('model_version', 'N/A')
            self.name = f"ANON-{session_id}"
    
    return TempAssessment(assessment_data, session_id)

def send_assessment_email(assessment, email_address, session_id):
    """Send assessment report via email"""
    try:
        # Prepare email content
        subject = f"Care Assessment Report - {assessment.patient_name}"
        
        # Format confidence as percentage
        confidence_display = f"{assessment.prediction_confidence}%" if assessment.prediction_confidence != 'N/A' else 'N/A'
        
        # Helper function to format scores
        def format_score(score):
            if score == 'N/A' or score is None:
                return 'Not assessed'
            return str(score)
        
        # Determine which cognitive test was actually used
        # Default values indicate which test was NOT used:
        # MMSE=20 and MoCA=18 are default values when the other test is selected
        mmse_score = assessment.mmse_score
        moca_score = assessment.moca_score
        
        # Check if these are the default values used when the other test is selected
        cognitive_test_used = None
        cognitive_score_display = ""
        
        if str(mmse_score) == '20' and str(moca_score) != '18':
            # MMSE is default (20), so MoCA was used
            cognitive_test_used = "MoCA"
            cognitive_score_display = f"""
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #667eea;">
                            <p style="margin: 0; font-weight: bold; color: #667eea;">MoCA Score</p>
                            <p style="margin: 5px 0 0 0; font-size: 18px;">{format_score(moca_score)}</p>
                        </div>"""
        elif str(moca_score) == '18' and str(mmse_score) != '20':
            # MoCA is default (18), so MMSE was used
            cognitive_test_used = "MMSE"
            cognitive_score_display = f"""
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #667eea;">
                            <p style="margin: 0; font-weight: bold; color: #667eea;">MMSE Score</p>
                            <p style="margin: 5px 0 0 0; font-size: 18px;">{format_score(mmse_score)}</p>
                        </div>"""
        else:
            # Neither is default, show both (family assessment case)
            cognitive_score_display = f"""
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #667eea;">
                            <p style="margin: 0; font-weight: bold; color: #667eea;">MMSE Score</p>
                            <p style="margin: 5px 0 0 0; font-size: 18px;">{format_score(mmse_score)}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #667eea;">
                            <p style="margin: 0; font-weight: bold; color: #667eea;">MoCA Score</p>
                            <p style="margin: 5px 0 0 0; font-size: 18px;">{format_score(moca_score)}</p>
                        </div>"""
        
        # Determine assessment type
        assessment_type = getattr(assessment, 'assessment_type', None)
        if not assessment_type:
            if str(mmse_score) == '20' or str(moca_score) == '18':
                assessment_type = 'Professional Assessment'
            else:
                assessment_type = 'Family Assessment'
        
        # Helper function to get response description
        def get_response_description(field_name, value):
            if not value:
                return 'Not answered'
            
            response_maps = {
                'memory_recent': {
                    '5': 'Excellent - Remembers everything clearly',
                    '4': 'Good - Minor forgetfulness',
                    '3': 'Fair - Some difficulty remembering',
                    '2': 'Poor - Frequently forgets',
                    '1': 'Very Poor - Cannot remember recent events'
                },
                'comprehension': {
                    '5': 'Excellent - No difficulty',
                    '4': 'Good - Occasional confusion',
                    '3': 'Fair - Some difficulty',
                    '2': 'Poor - Often confused',
                    '1': 'Very Poor - Cannot follow conversations'
                },
                'personal_care': {
                    '5': 'Independent - No help needed',
                    '4': 'Mostly Independent - Occasional reminders',
                    '3': 'Some Help Needed - Assistance with 1-2 activities',
                    '2': 'Much Help Needed - Assistance with most activities',
                    '1': 'Fully Dependent - Cannot do any personal care'
                },
                'household_tasks': {
                    '5': 'Independent - Manages everything well',
                    '4': 'Mostly Independent - Minor difficulties',
                    '3': 'Some Help Needed - Can do simple tasks',
                    '2': 'Much Help Needed - Cannot manage most tasks',
                    '1': 'Cannot Do - Completely dependent'
                },
                'mobility_safety': {
                    '5': 'Very Safe - Moves independently without concern',
                    '4': 'Mostly Safe - Occasional unsteadiness',
                    '3': 'Some Concerns - Uses walking aid sometimes',
                    '2': 'Safety Concerns - Frequent falls or near-falls',
                    '1': 'High Risk - Cannot move safely without help'
                },
                'mood_wellbeing': {
                    '5': 'Very Good - Generally happy and engaged',
                    '4': 'Good - Mostly positive mood',
                    '3': 'Fair - Some ups and downs',
                    '2': 'Poor - Often sad or withdrawn',
                    '1': 'Very Poor - Frequently depressed or anxious'
                },
                'social_support_level': {
                    '5': 'Excellent - Strong family and friend network',
                    '4': 'Good - Regular family contact and some friends',
                    '3': 'Fair - Some family support available',
                    '2': 'Poor - Limited family support',
                    '1': 'Very Poor - Isolated with minimal support'
                }
            }
            
            return response_maps.get(field_name, {}).get(str(value), f'Response: {value}')
        
        # Helper function to get friendly response description (exact same as form)
        def get_friendly_response_description(field_name, value):
            if not value:
                return 'Not answered'
            
            friendly_response_maps = {
                'memory_recent': {
                    '5': 'Excellent<br>Remembers everything clearly',
                    '4': 'Good<br>Minor forgetfulness',
                    '3': 'Fair<br>Some difficulty remembering',
                    '2': 'Poor<br>Frequently forgets',
                    '1': 'Very Poor<br>Cannot remember recent events'
                },
                'comprehension': {
                    '5': 'Excellent<br>No difficulty',
                    '4': 'Good<br>Occasional confusion',
                    '3': 'Fair<br>Some difficulty',
                    '2': 'Poor<br>Often confused',
                    '1': 'Very Poor<br>Cannot follow conversations'
                },
                'personal_care': {
                    '5': 'Independent<br>No help needed',
                    '4': 'Mostly Independent<br>Occasional reminders',
                    '3': 'Some Help Needed<br>Assistance with 1-2 activities',
                    '2': 'Much Help Needed<br>Assistance with most activities',
                    '1': 'Fully Dependent<br>Cannot do any personal care'
                },
                'household_tasks': {
                    '5': 'Independent<br>Manages everything well',
                    '4': 'Mostly Independent<br>Minor difficulties',
                    '3': 'Some Help Needed<br>Can do simple tasks',
                    '2': 'Much Help Needed<br>Cannot manage most tasks',
                    '1': 'Cannot Do<br>Completely dependent'
                },
                'mobility_safety': {
                    '5': 'Very Safe<br>Moves independently without concern',
                    '4': 'Mostly Safe<br>Occasional unsteadiness',
                    '3': 'Some Concerns<br>Uses walking aid sometimes',
                    '2': 'Safety Concerns<br>Frequent falls or near-falls',
                    '1': 'High Risk<br>Cannot move safely without help'
                },
                'mood_wellbeing': {
                    '5': 'Very Good<br>Generally happy and engaged',
                    '4': 'Good<br>Mostly positive mood',
                    '3': 'Fair<br>Some ups and downs',
                    '2': 'Poor<br>Often sad or withdrawn',
                    '1': 'Very Poor<br>Frequently depressed or anxious'
                },
                'social_support_level': {
                    '5': 'Excellent<br>Strong family and friend network',
                    '4': 'Good<br>Regular family contact and some friends',
                    '3': 'Fair<br>Some family support available',
                    '2': 'Poor<br>Limited family support',
                    '1': 'Very Poor<br>Isolated with minimal support'
                }
            }
            
            return friendly_response_maps.get(field_name, {}).get(str(value), f'Response: {value}')
        
        # Generate family assessment responses section if it's a family assessment
        family_responses_section = ""
        if assessment_type == 'Family Assessment':
            family_responses_section = f"""
                <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="color: #667eea; margin-top: 0;">Family Assessment Responses</h3>
                    <div style="display: grid; grid-template-columns: 1fr; gap: 15px;">
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Memory & Recent Events</p>
                            <p style="margin: 5px 0 0 0;">{get_friendly_response_description('memory_recent', getattr(assessment, 'memory_recent', None))}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Comprehension & Understanding</p>
                            <p style="margin: 5px 0 0 0;">{get_friendly_response_description('comprehension', getattr(assessment, 'comprehension', None))}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Personal Care Ability</p>
                            <p style="margin: 5px 0 0 0;">{get_friendly_response_description('personal_care', getattr(assessment, 'personal_care', None))}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Household Tasks</p>
                            <p style="margin: 5px 0 0 0;">{get_friendly_response_description('household_tasks', getattr(assessment, 'household_tasks', None))}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Mobility & Safety</p>
                            <p style="margin: 5px 0 0 0;">{get_friendly_response_description('mobility_safety', getattr(assessment, 'mobility_safety', None))}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Mood & Wellbeing</p>
                            <p style="margin: 5px 0 0 0;">{get_friendly_response_description('mood_wellbeing', getattr(assessment, 'mood_wellbeing', None))}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Social Support Level</p>
                            <p style="margin: 5px 0 0 0;">{get_friendly_response_description('social_support_level', getattr(assessment, 'social_support_level', None))}</p>
                        </div>
                    </div>
                </div>
            """
        
        frappe.logger().info(f"Email content prepared, sending to {email_address}")
        
        html_content = f"""
        <div style="font-family: Arial, sans-serif; max-width: 700px; margin: 0 auto;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
                <h1 style="margin: 0; font-size: 28px;">🏥 CareDecision Pro</h1>
                <p style="margin: 10px 0 0 0; font-size: 16px; opacity: 0.9;">Your Care Assessment Report</p>
            </div>
            
            <div style="background: white; padding: 30px; border: 1px solid #e0e0e0; border-top: none; border-radius: 0 0 10px 10px;">
                <h2 style="color: #333; margin-top: 0;">Assessment Summary</h2>
                
                <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="color: #667eea; margin-top: 0;">Patient Information</h3>
                    <p><strong>Name:</strong> {assessment.patient_name}</p>
                    <p><strong>Assessment Type:</strong> {assessment_type}</p>
                    <p><strong>Age:</strong> {assessment.age}</p>
                    <p><strong>Gender:</strong> {assessment.gender}</p>
                    <p><strong>Assessment Date:</strong> {assessment.assessment_date}</p>
                    <p><strong>Assessed By:</strong> {assessment.assessed_by}</p>
                </div>
                
                {family_responses_section}
                
                <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="color: #667eea; margin-top: 0;">AI Recommendation</h3>
                    <p><strong>Recommended Care Type:</strong> {assessment.predicted_care_type}</p>
                    <p><strong>Confidence Level:</strong> {confidence_display}</p>
                    <p><strong>Model Version:</strong> {assessment.model_version}</p>
                </div>
                
                <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="color: #667eea; margin-top: 0;">Assessment Scores</h3>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
                        {cognitive_score_display}
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #667eea;">
                            <p style="margin: 0; font-weight: bold; color: #667eea;">ADL Score</p>
                            <p style="margin: 5px 0 0 0; font-size: 18px;">{format_score(assessment.adl_score)}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #667eea;">
                            <p style="margin: 0; font-weight: bold; color: #667eea;">IADL Score</p>
                            <p style="margin: 5px 0 0 0; font-size: 18px;">{format_score(assessment.iadl_score)}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #667eea;">
                            <p style="margin: 0; font-weight: bold; color: #667eea;">GDS Score</p>
                            <p style="margin: 5px 0 0 0; font-size: 18px;">{format_score(assessment.gds_score)}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #667eea;">
                            <p style="margin: 0; font-weight: bold; color: #667eea;">Comorbidities</p>
                            <p style="margin: 5px 0 0 0; font-size: 18px;">{format_score(assessment.comorbidities)}</p>
                        </div>
                    </div>
                </div>
                
                <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="color: #667eea; margin-top: 0;">Functional Assessment</h3>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px;">
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Mobility</p>
                            <p style="margin: 5px 0 0 0;">{assessment.mobility}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Fall Risk</p>
                            <p style="margin: 5px 0 0 0;">{assessment.fall_risk}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Social Support</p>
                            <p style="margin: 5px 0 0 0;">{assessment.social_support}</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 6px; border-left: 4px solid #28a745;">
                            <p style="margin: 0; font-weight: bold; color: #28a745;">Living Situation</p>
                            <p style="margin: 5px 0 0 0;">{assessment.living_situation}</p>
                        </div>
                    </div>
                </div>
                
                <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h3 style="color: #667eea; margin-top: 0;">Medical Information</h3>
                    <p><strong>Primary Diagnosis:</strong> {assessment.primary_diagnosis}</p>
                </div>
                
                <div style="background: #e8f5e8; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #28a745;">
                    <h3 style="color: #155724; margin-top: 0;">📋 Next Steps</h3>
                    <ul style="margin: 10px 0; padding-left: 20px;">
                        <li>Review the assessment summary and scores above</li>
                        <li>Consult with healthcare professionals about the results</li>
                        <li>Consider creating a free account for ongoing support and tracking</li>
                        <li>Explore our referral program for financial assistance</li>
                    </ul>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="https://caredecisionpro.com/register" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 15px 30px; text-decoration: none; border-radius: 25px; display: inline-block; font-weight: bold;">
                        🚀 Create Free Account
                    </a>
                </div>
                
                <div style="border-top: 1px solid #e0e0e0; padding-top: 20px; margin-top: 30px; font-size: 14px; color: #666;">
                    <p><strong>Important:</strong> This assessment is a starting point for care planning. 
                    Always consult with qualified healthcare professionals for medical decisions.</p>
                    
                    <p><strong>Privacy:</strong> Your assessment data is protected and will be automatically 
                    deleted after 30 days unless you create an account.</p>
                </div>
            </div>
            
            <div style="text-align: center; margin-top: 20px; font-size: 12px; color: #999;">
                <p>CareDecision Pro - AI-Powered Care Placement Platform</p>
                <p>Report ID: {assessment.name} | Generated: {frappe.utils.now()}</p>
            </div>
        </div>
        """
        
        # Send email using Frappe's email system
        frappe.sendmail(
            recipients=[email_address],
            subject=subject,
            message=html_content,
            now=True
        )
        
        frappe.logger().info(f"Assessment email sent successfully to {email_address}")
        return True
        
    except Exception as e:
        frappe.logger().error(f"Error sending assessment email: {str(e)}")
        return False

def generate_assessment_pdf_content(assessment):
    """Generate the content for the PDF report"""
    
    # Safely get assessment data with fallbacks
    patient_name = getattr(assessment, 'patient_name', None) or 'Unknown Patient'
    age = getattr(assessment, 'age', None) or 'N/A'
    gender = getattr(assessment, 'gender', None) or 'N/A'
    assessment_date = getattr(assessment, 'assessment_date', None) or frappe.utils.nowdate()
    assessed_by = getattr(assessment, 'assessed_by', None) or 'System'
    
    # Create a simple HTML template for the PDF
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Assessment Report - {patient_name}</title>
        <style>
            body {{ 
                font-family: Arial, sans-serif; 
                margin: 0; 
                padding: 40px;
                line-height: 1.6;
                color: #333;
                background: white;
            }}
            .header {{ 
                text-align: center; 
                border-bottom: 2px solid #667eea; 
                padding-bottom: 20px; 
                margin-bottom: 30px; 
            }}
            .header h1 {{
                color: #333;
                margin-bottom: 10px;
                font-size: 28px;
            }}
            .section {{ 
                margin-bottom: 30px; 
                page-break-inside: avoid;
            }}
            .section h2 {{ 
                color: #667eea; 
                border-bottom: 1px solid #ddd; 
                padding-bottom: 10px; 
                margin-top: 0;
                font-size: 20px;
            }}
            .detail-row {{ 
                display: table;
                width: 100%;
                margin-bottom: 8px; 
                padding: 4px 0;
            }}
            .label {{ 
                display: table-cell;
                font-weight: bold; 
                color: #555; 
                width: 40%;
                vertical-align: top;
            }}
            .value {{ 
                display: table-cell;
                color: #333; 
                width: 60%;
                vertical-align: top;
            }}
            .prediction {{ 
                background: #f8f9fa; 
                padding: 20px; 
                border-radius: 8px; 
                margin-top: 20px; 
                border-left: 4px solid #667eea;
                page-break-inside: avoid;
            }}
            .prediction h3 {{ 
                color: #667eea; 
                margin-top: 0; 
                margin-bottom: 15px;
                font-size: 18px;
            }}
            .footer {{
                margin-top: 40px;
                padding-top: 20px;
                border-top: 1px solid #ddd;
                font-size: 12px;
                color: #666;
                text-align: center;
            }}
            .logo {{
                font-size: 24px;
                font-weight: bold;
                color: #667eea;
                margin-bottom: 10px;
            }}
        </style>
    </head>
    <body>
        
        <div class="header">
            <div class="logo">CareDecision Pro</div>
            <h1>Care Assessment Report</h1>
            <p>Generated on {frappe.utils.nowdate()}</p>
        </div>
        
        <div class="section">
            <h2>Patient Information</h2>
            <div class="detail-row">
                <span class="label">Patient Name:</span>
                <span class="value">{patient_name}</span>
            </div>
            <div class="detail-row">
                <span class="label">Assessment Type:</span>
                <span class="value">{getattr(assessment, 'assessment_type', 'Professional Assessment')}</span>
            </div>
            <div class="detail-row">
                <span class="label">Age:</span>
                <span class="value">{age}</span>
            </div>
            <div class="detail-row">
                <span class="label">Gender:</span>
                <span class="value">{gender}</span>
            </div>
            <div class="detail-row">
                <span class="label">Assessment Date:</span>
                <span class="value">{assessment_date}</span>
            </div>
            <div class="detail-row">
                <span class="label">Assessed By:</span>
                <span class="value">{assessed_by}</span>
            </div>
        </div>
        
        <div class="section">
            <h2>Cognitive Assessment</h2>
            <div class="detail-row">
                <span class="label">MMSE Score:</span>
                <span class="value">{getattr(assessment, 'mmse_score', None) or 'N/A'}/30</span>
            </div>
            <div class="detail-row">
                <span class="label">MoCA Score:</span>
                <span class="value">{getattr(assessment, 'moca_score', None) or 'N/A'}/30</span>
            </div>
            <div class="detail-row">
                <span class="label">GDS Score:</span>
                <span class="value">{getattr(assessment, 'gds_score', None) or 'N/A'}</span>
            </div>
        </div>
        
        <div class="section">
            <h2>Functional Assessment</h2>
            <div class="detail-row">
                <span class="label">ADL Score:</span>
                <span class="value">{getattr(assessment, 'adl_score', None) or 'N/A'}/6</span>
            </div>
            <div class="detail-row">
                <span class="label">IADL Score:</span>
                <span class="value">{getattr(assessment, 'iadl_score', None) or 'N/A'}/8</span>
            </div>
            <div class="detail-row">
                <span class="label">Mobility:</span>
                <span class="value">{getattr(assessment, 'mobility', None) or 'N/A'}</span>
            </div>
            <div class="detail-row">
                <span class="label">Fall Risk:</span>
                <span class="value">{getattr(assessment, 'fall_risk', None) or 'N/A'}</span>
            </div>
        </div>
        
        <div class="section">
            <h2>Medical Information</h2>
            <div class="detail-row">
                <span class="label">Primary Diagnosis:</span>
                <span class="value">{getattr(assessment, 'primary_diagnosis', None) or 'N/A'}</span>
            </div>
            <div class="detail-row">
                <span class="label">Comorbidities:</span>
                <span class="value">{getattr(assessment, 'comorbidities', None) or 'N/A'}</span>
            </div>
        </div>
        
        <div class="prediction">
            <h3>AI-Powered Care Recommendation</h3>
            <div class="detail-row">
                <span class="label">Recommended Care Type:</span>
                <span class="value" style="font-weight: bold; color: #667eea;">{getattr(assessment, 'predicted_care_type', None) or 'N/A'}</span>
            </div>
            <div class="detail-row">
                <span class="label">Confidence Level:</span>
                <span class="value">{(getattr(assessment, 'prediction_confidence', 0) or 0):.1f}%</span>
            </div>
            <div class="detail-row">
                <span class="label">Model Version:</span>
                <span class="value">{getattr(assessment, 'model_version', None) or 'N/A'}</span>
            </div>
        </div>
        
        <div class="section">
            <h2>Notes</h2>
            <p>This assessment was conducted using CareDecision Pro's AI-powered platform. 
            The recommendation is based on comprehensive analysis of cognitive, functional, 
            and medical factors. Please consult with healthcare professionals for final 
            care decisions.</p>
        </div>
        
        <div class="footer">
            <p><strong>CareDecision Pro</strong> - AI-Powered Care Placement Platform</p>
            <p>Report ID: {assessment.name} | Generated: {frappe.utils.now()}</p>
            <p>This report is confidential and intended for healthcare professionals only.</p>
        </div>
    </body>
    </html>
    """
    
    return html_content

def create_pdf_file(html_content, filename):
    """Create a PDF file from HTML content using pdfkit"""
    try:
        frappe.logger().info("Attempting to import pdfkit...")
        import pdfkit
        frappe.logger().info("pdfkit imported successfully")
        
        # Configure pdfkit options for better PDF output
        options = {
            'page-size': 'A4',
            'margin-top': '0.75in',
            'margin-right': '0.75in',
            'margin-bottom': '0.75in',
            'margin-left': '0.75in',
            'encoding': "UTF-8",
            'no-outline': None,
            'enable-local-file-access': None,
            'print-media-type': None,
            'dpi': 300,
            'image-dpi': 300,
            'image-quality': 100,
            'quiet': ''
        }
        
        frappe.logger().info("Converting HTML to PDF...")
        # Convert HTML to PDF
        pdf_content = pdfkit.from_string(html_content, False, options=options)
        frappe.logger().info("PDF conversion completed")
        
        # Create a simple file path without Frappe file doctype
        import os
        from datetime import datetime
        
        # Create a unique filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"assessment_report_{timestamp}.pdf"
        
        # Save PDF content to file in public directory
        file_path = frappe.get_site_path('public', 'files', safe_filename)
        frappe.logger().info(f"Saving PDF to: {file_path}")
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'wb') as f:
            f.write(pdf_content)
        frappe.logger().info("PDF file saved successfully")
        
        # Return a simple file info object
        return type('FileInfo', (), {
            'file_url': f'/files/{safe_filename}',
            'file_name': safe_filename
        })()
        
    except ImportError as e:
        # Fallback: Create an HTML file if pdfkit is not available
        frappe.logger().warning(f"pdfkit not available: {str(e)}, creating HTML report instead")
        
        import os
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        html_filename = f"assessment_report_{timestamp}.html"
        
        # Save HTML content to file
        file_path = frappe.get_site_path('public', 'files', html_filename)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return type('FileInfo', (), {
            'file_url': f'/files/{html_filename}',
            'file_name': html_filename
        })()
        
    except Exception as e:
        frappe.logger().error(f"Error creating PDF file: {str(e)}")
        frappe.logger().error(f"Exception type: {type(e).__name__}")
        import traceback
        frappe.logger().error(f"Traceback: {traceback.format_exc()}")
        raise e

@frappe.whitelist(allow_guest=True, methods=["GET"])
def get_global_summary():
    """
    Get global summary statistics for all users
    
    GET /api/method/care_placement.www.product.api.get_global_summary
    
    Returns:
    {
        "success": true,
        "data": {
            "total_assessments": 150,
            "total_patients": 75,
            "total_users": 25,
            "assessments_this_month": 12
        }
    }
    """
    try:
        # Set permissions for guest access
        frappe.local.flags.ignore_csrf = True
        frappe.set_user("Administrator")
        frappe.local.flags.ignore_permissions = True
        
        frappe.logger().info("=== GLOBAL SUMMARY STARTED ===")
        
        # Get total assessments across all users
        total_assessments = frappe.db.sql("""
            SELECT COUNT(*) as count
            FROM `tabPatient Assessment`
            WHERE status = 'Completed'
        """, as_dict=True)[0]['count']
        
        # Get total patients across all users
        total_patients = frappe.db.sql("""
            SELECT COUNT(*) as count
            FROM `tabCare Patient Profile`
        """, as_dict=True)[0]['count']
        
        # Get total users (excluding Guest and Administrator)
        total_users = frappe.db.sql("""
            SELECT COUNT(*) as count
            FROM `tabUser`
            WHERE name NOT IN ('Guest', 'Administrator')
            AND enabled = 1
        """, as_dict=True)[0]['count']
        
        # Get assessments this month
        current_month = frappe.utils.nowdate()[:7]  # YYYY-MM format
        assessments_this_month = frappe.db.sql("""
            SELECT COUNT(*) as count
            FROM `tabPatient Assessment`
            WHERE status = 'Completed'
            AND DATE_FORMAT(creation, '%%Y-%%m') = %s
        """, (current_month,), as_dict=True)[0]['count']
        
        frappe.logger().info(f"Global summary - Assessments: {total_assessments}, Patients: {total_patients}, Users: {total_users}, This Month: {assessments_this_month}")
        
        return {
            'success': True,
            'data': {
                'total_assessments': total_assessments,
                'total_patients': total_patients,
                'total_users': total_users,
                'assessments_this_month': assessments_this_month
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error getting global summary: {str(e)}")
        return {
            'success': False,
            'error': f'Failed to get global summary: {str(e)}'
        }

