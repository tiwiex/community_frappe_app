# Copyright (c) 2025, Care Placement Team and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class CareSettings(Document):
    def validate(self):
        """Validate care settings"""
        # Validate model comparison setting
        valid_comparison_values = ["side_by_side", "original_only", "v1_only", "user_choice"]
        if self.default_model_comparison not in valid_comparison_values:
            frappe.throw(f"Invalid model comparison setting. Must be one of: {', '.join(valid_comparison_values)}")

        # Validate primary model preference
        valid_primary_values = ["original", "v1", "highest_confidence"]
        if self.primary_model_preference not in valid_primary_values:
            frappe.throw(f"Invalid primary model preference. Must be one of: {', '.join(valid_primary_values)}")

@frappe.whitelist()
def get_care_settings():
    """Get all care settings"""
    try:
        settings = frappe.get_single("Care Settings")
        return {
            "success": True,
            "settings": {
                "default_model_comparison": settings.default_model_comparison,
                "primary_model_preference": settings.primary_model_preference,
                "show_confidence_scores": settings.show_confidence_scores,
                "show_model_versions": settings.show_model_versions,
                "show_clinical_recommendations": settings.show_clinical_recommendations,
                "show_patient_analysis": settings.show_patient_analysis,
                "show_next_steps": settings.show_next_steps,
                "show_agreement_analysis": settings.show_agreement_analysis,
                "auto_save_assessments": settings.auto_save_assessments,
                "enable_model_comparison": settings.enable_model_comparison,
                "log_prediction_details": settings.log_prediction_details,
                "enable_debug_mode": settings.enable_debug_mode,
                # DeepSeek settings
                "enable_deepseek": getattr(settings, 'enable_deepseek', False),
                "deepseek_api_key": getattr(settings, 'deepseek_api_key', ''),
                "deepseek_model": getattr(settings, 'deepseek_model', 'deepseek-chat'),
                "deepseek_temperature": getattr(settings, 'deepseek_temperature', 0.7),
                "deepseek_max_tokens": getattr(settings, 'deepseek_max_tokens', 4000)
            }
        }
    except Exception as e:
        frappe.logger().error(f"Error getting care settings: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "settings": get_default_settings()
        }

def get_default_settings():
    """Get default settings when none exist"""
    return {
        "default_model_comparison": "side_by_side",
        "primary_model_preference": "v1",
        "show_confidence_scores": True,
        "show_model_versions": True,
        "show_clinical_recommendations": True,
        "show_patient_analysis": True,
        "show_next_steps": True,
        "show_agreement_analysis": True,
        "auto_save_assessments": True,
        "enable_model_comparison": True,
        "log_prediction_details": False,
        "enable_debug_mode": False
    }

@frappe.whitelist()
def get_model_comparison_setting():
    """Get the current model comparison display setting"""
    try:
        settings = frappe.get_single("Care Settings")
        return settings.default_model_comparison
    except:
        return "side_by_side"

@frappe.whitelist()
def get_primary_model_preference():
    """Get the primary model preference for saving"""
    try:
        settings = frappe.get_single("Care Settings")
        return settings.primary_model_preference
    except:
        return "v1"

@frappe.whitelist()
def update_care_settings(**kwargs):
    """Update care settings"""
    try:
        settings = frappe.get_single("Care Settings")

        # Update fields that are provided
        for field, value in kwargs.items():
            if hasattr(settings, field):
                setattr(settings, field, value)

        settings.save()
        return {"success": True, "message": "Settings updated successfully"}
    except Exception as e:
        frappe.logger().error(f"Error updating care settings: {str(e)}")
        return {"success": False, "message": str(e)}

@frappe.whitelist()
def initialize_care_settings():
    """Initialize care settings with defaults if they don't exist"""
    try:
        # Try to get existing settings
        settings = frappe.get_single("Care Settings")
        return {"success": True, "message": "Settings already exist"}
    except:
        # Create new settings with defaults
        try:
            settings = frappe.new_doc("Care Settings")
            default_settings = get_default_settings()

            for field, value in default_settings.items():
                if hasattr(settings, field):
                    setattr(settings, field, value)

            settings.save()
            return {"success": True, "message": "Default settings initialized"}
        except Exception as e:
            frappe.logger().error(f"Error initializing care settings: {str(e)}")
            return {"success": False, "message": str(e)}
