# -*- coding: utf-8 -*-
"""
Scheduled Tasks for Care Placement App
Background tasks for model performance monitoring and reporting
"""

import frappe
from frappe.utils import now_datetime, add_days, get_datetime
import json
from datetime import datetime, timedelta

def daily_model_performance_check():
    """Daily task to check ML model performance and accuracy"""
    try:
        frappe.logger().info("Starting daily model performance check")
        
        # Get predictions from the last 24 hours
        yesterday = add_days(now_datetime(), -1)
        
        recent_predictions = frappe.db.sql("""
            SELECT name, predicted_care_type, confidence_score, prediction_date
            FROM `tabPatient Assessment`
            WHERE prediction_date >= %s
            AND prediction_status = 'Completed'
        """, (yesterday,), as_dict=True)
        
        if not recent_predictions:
            frappe.logger().info("No recent predictions found for performance check")
            return
        
        # Calculate performance metrics
        total_predictions = len(recent_predictions)
        high_confidence_predictions = len([p for p in recent_predictions if p.confidence_score >= 80])
        low_confidence_predictions = len([p for p in recent_predictions if p.confidence_score < 60])
        
        # Create performance summary
        performance_summary = {
            'date': now_datetime().strftime('%Y-%m-%d'),
            'total_predictions': total_predictions,
            'high_confidence_count': high_confidence_predictions,
            'low_confidence_count': low_confidence_predictions,
            'high_confidence_percentage': (high_confidence_predictions / total_predictions) * 100 if total_predictions > 0 else 0,
            'average_confidence': sum([p.confidence_score for p in recent_predictions]) / total_predictions if total_predictions > 0 else 0
        }
        
        # Log performance metrics
        frappe.logger().info(f"Daily Performance Summary: {json.dumps(performance_summary, indent=2)}")
        
        # Alert if performance is below threshold
        if performance_summary['high_confidence_percentage'] < 70:
            frappe.logger().warning(f"Model performance alert: Only {performance_summary['high_confidence_percentage']:.1f}% high confidence predictions")
            
            # You could send email alerts here
            # send_performance_alert(performance_summary)
        
        # Store performance data (you could create a DocType for this)
        # create_performance_record(performance_summary)
        
        frappe.logger().info("Daily model performance check completed successfully")
        
    except Exception as e:
        frappe.logger().error(f"Error in daily model performance check: {str(e)}")

def weekly_prediction_report():
    """Weekly task to generate prediction analytics report"""
    try:
        frappe.logger().info("Starting weekly prediction report generation")
        
        # Get predictions from the last 7 days
        week_ago = add_days(now_datetime(), -7)
        
        weekly_predictions = frappe.db.sql("""
            SELECT 
                predicted_care_type,
                confidence_score,
                prediction_date,
                age,
                mmse_score,
                care_complexity_index
            FROM `tabPatient Assessment`
            WHERE prediction_date >= %s
            AND prediction_status = 'Completed'
            ORDER BY prediction_date DESC
        """, (week_ago,), as_dict=True)
        
        if not weekly_predictions:
            frappe.logger().info("No predictions found for weekly report")
            return
        
        # Generate analytics
        analytics = generate_weekly_analytics(weekly_predictions)
        
        # Log the report
        frappe.logger().info(f"Weekly Prediction Report: {json.dumps(analytics, indent=2)}")
        
        # You could email this report to administrators
        # send_weekly_report(analytics)
        
        frappe.logger().info("Weekly prediction report generated successfully")
        
    except Exception as e:
        frappe.logger().error(f"Error in weekly prediction report: {str(e)}")

def generate_weekly_analytics(predictions):
    """Generate analytics from weekly prediction data"""
    total_predictions = len(predictions)
    
    if total_predictions == 0:
        return {'message': 'No predictions to analyze'}
    
    # Care type distribution
    care_type_counts = {}
    for pred in predictions:
        care_type = pred.predicted_care_type
        care_type_counts[care_type] = care_type_counts.get(care_type, 0) + 1
    
    # Confidence statistics
    confidences = [pred.confidence_score for pred in predictions]
    avg_confidence = sum(confidences) / len(confidences)
    high_confidence_count = len([c for c in confidences if c >= 80])
    
    # Age group analysis
    age_groups = {'18-65': 0, '66-80': 0, '81+': 0}
    for pred in predictions:
        age = pred.age
        if age <= 65:
            age_groups['18-65'] += 1
        elif age <= 80:
            age_groups['66-80'] += 1
        else:
            age_groups['81+'] += 1
    
    # Cognitive score analysis
    mmse_scores = [pred.mmse_score for pred in predictions if pred.mmse_score]
    avg_mmse = sum(mmse_scores) / len(mmse_scores) if mmse_scores else 0
    
    # Complexity analysis
    complexity_scores = [pred.care_complexity_index for pred in predictions if pred.care_complexity_index]
    avg_complexity = sum(complexity_scores) / len(complexity_scores) if complexity_scores else 0
    
    return {
        'period': f"{add_days(now_datetime(), -7).strftime('%Y-%m-%d')} to {now_datetime().strftime('%Y-%m-%d')}",
        'total_predictions': total_predictions,
        'care_type_distribution': care_type_counts,
        'confidence_stats': {
            'average_confidence': round(avg_confidence, 2),
            'high_confidence_count': high_confidence_count,
            'high_confidence_percentage': round((high_confidence_count / total_predictions) * 100, 2)
        },
        'demographics': {
            'age_groups': age_groups,
            'average_mmse_score': round(avg_mmse, 2),
            'average_complexity_index': round(avg_complexity, 2)
        }
    }

def cleanup_old_predictions():
    """Clean up old prediction records (optional maintenance task)"""
    try:
        # Keep predictions for 1 year, archive older ones
        cutoff_date = add_days(now_datetime(), -365)
        
        old_predictions = frappe.db.sql("""
            SELECT name FROM `tabPatient Assessment`
            WHERE prediction_date < %s
            AND prediction_status = 'Completed'
        """, (cutoff_date,))
        
        if old_predictions:
            frappe.logger().info(f"Found {len(old_predictions)} old predictions for archival")
            # You could implement archival logic here
            # archive_old_predictions(old_predictions)
        
    except Exception as e:
        frappe.logger().error(f"Error in cleanup task: {str(e)}")

def check_model_drift():
    """Check for model drift by analyzing recent prediction patterns"""
    try:
        # Get recent predictions for drift analysis
        recent_date = add_days(now_datetime(), -30)
        
        recent_predictions = frappe.db.sql("""
            SELECT predicted_care_type, confidence_score, prediction_date
            FROM `tabPatient Assessment`
            WHERE prediction_date >= %s
            AND prediction_status = 'Completed'
            ORDER BY prediction_date
        """, (recent_date,), as_dict=True)
        
        if len(recent_predictions) < 50:  # Need sufficient data
            frappe.logger().info("Insufficient data for model drift analysis")
            return
        
        # Analyze confidence trends over time
        # Split into two periods and compare
        mid_point = len(recent_predictions) // 2
        early_period = recent_predictions[:mid_point]
        late_period = recent_predictions[mid_point:]
        
        early_avg_confidence = sum([p.confidence_score for p in early_period]) / len(early_period)
        late_avg_confidence = sum([p.confidence_score for p in late_period]) / len(late_period)
        
        confidence_drift = abs(early_avg_confidence - late_avg_confidence)
        
        if confidence_drift > 10:  # Threshold for significant drift
            frappe.logger().warning(f"Potential model drift detected: confidence change of {confidence_drift:.2f}%")
            # You could trigger model retraining or alerts here
        
        frappe.logger().info(f"Model drift check completed. Confidence drift: {confidence_drift:.2f}%")
        
    except Exception as e:
        frappe.logger().error(f"Error in model drift check: {str(e)}")
