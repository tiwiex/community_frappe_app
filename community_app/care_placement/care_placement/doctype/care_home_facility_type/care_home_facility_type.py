import frappe
from frappe.model.document import Document

class CareHomeFacilityType(Document):
    """Child table for care home facility types"""
    
    def before_save(self):
        """Set the display field to show the facility type name"""
        if self.facility_type:
            self.facility_type_display = self.facility_type 