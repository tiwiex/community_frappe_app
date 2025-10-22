import frappe
from frappe.model.document import Document
import math

class CareHome(Document):
    """Care Home doctype for managing care facilities"""
    
    def before_insert(self):
        """Set creation timestamp"""
        if not self.created_at:
            self.created_at = frappe.utils.now_datetime()
    
    def before_save(self):
        """Set update timestamp"""
        self.updated_at = frappe.utils.now_datetime()
    
    def validate(self):
        """Validate care home data"""
        if not self.care_home_name:
            frappe.throw("Care home name is required")
        
        if not self.address:
            frappe.throw("Address is required")
        
        if not self.city:
            frappe.throw("City is required")
        
        if not self.state:
            frappe.throw("State is required")
        
        if not self.zip_code:
            frappe.throw("ZIP code is required")
        
        # Validate rating range
        if self.rating and (self.rating < 1 or self.rating > 5):
            frappe.throw("Rating must be between 1 and 5")
        
        # Validate capacity and occupancy
        if self.capacity and self.current_occupancy:
            if self.current_occupancy > self.capacity:
                frappe.throw("Current occupancy cannot exceed total capacity")

@frappe.whitelist()
def get_nearby_care_homes(patient_zip_code, radius_miles=25, care_level=None, max_results=10):
    """Get care homes within specified radius of patient's ZIP code"""
    try:
        # Bypass CSRF for logged-in users
        if frappe.session.user != "Guest":
            frappe.local.flags.ignore_csrf = True
        
        # Convert parameters to correct types
        radius_miles = float(radius_miles) if radius_miles else 25.0
        max_results = int(max_results) if max_results else 10
        
        frappe.logger().info(f"DEBUG: get_nearby_care_homes called with patient_zip_code={patient_zip_code}, care_level={care_level}, radius_miles={radius_miles} (type: {type(radius_miles)})")
        
        # Get patient's ZIP code coordinates (you'll need to implement ZIP code to coordinates mapping)
        patient_coords = get_zip_code_coordinates(patient_zip_code)
        frappe.logger().info(f"DEBUG: patient_coords for {patient_zip_code}: {patient_coords}")
        
        if not patient_coords:
            return {
                'success': False,
                'message': 'Could not find coordinates for the provided ZIP code'
            }
        
        # Get all active care homes
        care_homes = frappe.get_all(
            "Care Home",
            filters={"is_active": 1},
            fields=["name", "care_home_name", "assisted_living", "memory_care", "skilled_nursing", 
                   "independent_living", "home_care", "continuing_care", "residential_care",
                   "address", "city", "state", "zip_code", "phone", "email", "website", 
                   "contact_person", "capacity", "current_occupancy",
                   "monthly_rate_min", "monthly_rate_max", "accepts_medicare", "accepts_medicaid",
                   "accepts_private_pay", "accepts_insurance", "rating", "description"]
        )
        frappe.logger().info(f"DEBUG: Found {len(care_homes)} active care homes")
        
        # Filter by care level if specified
        if care_level:
            # Define care level mapping - include all relevant facility types
            care_level_mapping = {
                "Home_Care": ["Home Care", "Assisted Living", "Memory Care"],  # Home care patients can consider multiple options
                "Home Care": ["Home Care", "Assisted Living", "Memory Care"],
                "Assisted_Living": ["Assisted Living"],
                "Assisted Living": ["Assisted Living"],
                "Memory_Care": ["Memory Care"],
                "Memory Care": ["Memory Care"],
                "Skilled_Nursing": ["Skilled Nursing"],
                "Skilled Nursing": ["Skilled Nursing"],
                "Independent_Living": ["Independent Living"],
                "Independent Living": ["Independent Living"]
            }
            
            # Get the mapped care levels for the requested care level
            mapped_care_levels = care_level_mapping.get(care_level, [care_level])
            frappe.logger().info(f"DEBUG: care_level={care_level} mapped to {mapped_care_levels}")
            
            # Filter care homes that offer any of the mapped facility types
            filtered_care_homes = []
            for ch in care_homes:
                # Check checkbox fields for matching facility types
                facility_types = []
                if ch.assisted_living:
                    facility_types.append("Assisted Living")
                if ch.memory_care:
                    facility_types.append("Memory Care")
                if ch.skilled_nursing:
                    facility_types.append("Skilled Nursing")
                if ch.independent_living:
                    facility_types.append("Independent Living")
                if ch.home_care:
                    facility_types.append("Home Care")
                if ch.continuing_care:
                    facility_types.append("Continuing Care Retirement Community")
                if ch.residential_care:
                    facility_types.append("Residential Care Home")
                
                # Check if any of the mapped care levels are in the facility types
                matches = any(level in facility_types for level in mapped_care_levels)
                frappe.logger().info(f"DEBUG: {ch.care_home_name} has facility_types={facility_types}, matches={matches}")
                if matches:
                    filtered_care_homes.append(ch)
            
            frappe.logger().info(f"DEBUG: After filtering by care level, {len(filtered_care_homes)} care homes remain")
            care_homes = filtered_care_homes
        
        # Calculate distances and filter by radius
        nearby_homes = []
        for care_home in care_homes:
            care_home_coords = get_zip_code_coordinates(care_home.zip_code)
            if care_home_coords:
                distance = calculate_distance(patient_coords, care_home_coords)
                if distance <= radius_miles:
                    care_home['distance_miles'] = round(distance, 1)
                    care_home['availability'] = calculate_availability(care_home)
                    nearby_homes.append(care_home)
        
        # If no results found within radius, try expanding search
        original_radius = radius_miles
        search_attempts = []
        
        if len(nearby_homes) == 0 and radius_miles <= 25:
            # Try expanding search radius progressively
            expanded_radii = [50, 100, 150]
            for expanded_radius in expanded_radii:
                frappe.logger().info(f"DEBUG: No results in {radius_miles} miles, trying {expanded_radius} miles")
                nearby_homes = []
                for care_home in care_homes:
                    care_home_coords = get_zip_code_coordinates(care_home.zip_code)
                    if care_home_coords:
                        distance = calculate_distance(patient_coords, care_home_coords)
                        if distance <= expanded_radius:
                            care_home['distance_miles'] = round(distance, 1)
                            care_home['availability'] = calculate_availability(care_home)
                            nearby_homes.append(care_home)
                
                if len(nearby_homes) > 0:
                    radius_miles = expanded_radius
                    search_attempts.append(f"Expanded search to {expanded_radius} miles")
                    break
        
        # Sort by distance and rating
        nearby_homes.sort(key=lambda x: (x['distance_miles'], -(x['rating'] or 0)))
        
        # Limit results
        nearby_homes = nearby_homes[:max_results]
        
        return {
            'success': True,
            'message': {
                'care_homes': nearby_homes,
                'total_found': len(nearby_homes),
                'search_radius': radius_miles,
                'original_radius': original_radius,
                'patient_zip_code': patient_zip_code,
                'search_expanded': radius_miles > original_radius,
                'search_notes': search_attempts
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error finding nearby care homes: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to find nearby care homes: {str(e)}'
        }

def get_zip_code_coordinates(zip_code):
    """
    Get coordinates for a ZIP code using a simple mapping
    """
    if not zip_code:
        return None
    
    # Sample ZIP code mappings (you can expand this)
    zip_mappings = {
        # New York
        '10001': (40.7505, -73.9965),
        '10002': (40.7168, -73.9861),
        '10003': (40.7317, -73.9890),
        '10004': (40.6892, -74.0145),
        '10005': (40.7060, -74.0088),
        
        # Los Angeles
        '90210': (34.1030, -118.4105),
        '90211': (34.0668, -118.3817),
        '90212': (34.0668, -118.3817),
        '90001': (34.0522, -118.2437),
        '90002': (34.0236, -118.2468),
        
        # Chicago
        '60601': (41.8857, -87.6225),
        '60602': (41.8857, -87.6225),
        '60603': (41.8807, -87.6295),
        '60604': (41.8776, -87.6279),
        '60605': (41.8673, -87.6194),
        
        # Houston
        '77001': (29.7604, -95.3698),
        '77002': (29.7604, -95.3698),
        '77003': (29.7508, -95.3621),
        '77004': (29.7297, -95.3660),
        '77005': (29.7297, -95.3660),
        
        # Miami
        '33101': (25.7617, -80.1918),
        '33102': (25.7617, -80.1918),
        '33103': (25.7617, -80.1918),
        '33104': (25.7617, -80.1918),
        '33105': (25.7617, -80.1918),
        
        # San Francisco
        '94102': (37.7749, -122.4194),
        '94103': (37.7749, -122.4194),
        '94104': (37.7749, -122.4194),
        '94105': (37.7749, -122.4194),
        '94107': (37.7749, -122.4194),
        
        # Seattle
        '98101': (47.6062, -122.3321),
        '98102': (47.6062, -122.3321),
        '98103': (47.6062, -122.3321),
        '98104': (47.6062, -122.3321),
        '98105': (47.6062, -122.3321),
        
        # Boston
        '02101': (42.3601, -71.0589),
        '02102': (42.3601, -71.0589),
        '02103': (42.3601, -71.0589),
        '02104': (42.3601, -71.0589),
        '02105': (42.3601, -71.0589),
        
        # Washington DC
        '20001': (38.9072, -77.0369),
        '20002': (38.9072, -77.0369),
        '20003': (38.9072, -77.0369),
        '20004': (38.9072, -77.0369),
        '20005': (38.9072, -77.0369),
        
        # Austin, TX
        '78701': (30.2672, -97.7431),
        '78702': (30.2672, -97.7431),
        '78703': (30.2672, -97.7431),
        '78704': (30.2672, -97.7431),
        '78705': (30.2672, -97.7431),
        '78731': (30.2672, -97.7431),
        '78751': (30.2672, -97.7431),
        
        # Round Rock, TX
        '78664': (30.5083, -97.6789),
        
        # Houston, TX
        '77024': (29.7604, -95.3698),  # Memorial area
        '77056': (29.7604, -95.3698),  # Galleria area
        '77063': (29.7604, -95.3698),  # Westside
        '77019': (29.7604, -95.3698),  # River Oaks
        '77006': (29.7604, -95.3698),  # Museum District
        '77098': (29.7604, -95.3698),  # Upper Kirby
        '77027': (29.7604, -95.3698),  # River Oaks/Greenway
        '77046': (29.7604, -95.3698),  # Medical Center
        '77030': (29.7604, -95.3698),  # Medical Center
        '77025': (29.7604, -95.3698),  # Bellaire
        '77401': (29.7604, -95.3698),  # Bellaire
        '77479': (29.6088, -95.6348),  # Sugar Land
        '77478': (29.6088, -95.6348),  # Sugar Land
        '77496': (29.6088, -95.6348),  # Sugar Land
        '77498': (29.6088, -95.6348),  # Sugar Land
        
        # Dallas, TX
        '75248': (32.7767, -96.7970),
        
        # Plano, TX
        '75024': (33.0198, -96.6989),
        '75093': (33.0198, -96.6989),
        
        # San Antonio, TX
        '78209': (29.4241, -98.4936),
        '78258': (29.4241, -98.4936),
        
        # Fort Worth, TX
        '76104': (32.7555, -97.3308),
        '76107': (32.7555, -97.3308),
    }
    
    return zip_mappings.get(zip_code)

def calculate_distance(coord1, coord2):
    """Calculate distance between two coordinates using Haversine formula"""
    if not coord1 or not coord2:
        return float('inf')
    
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Earth's radius in miles
    r = 3956
    
    return c * r

def calculate_availability(care_home):
    """Calculate availability percentage for a care home"""
    if not care_home.capacity or care_home.capacity == 0:
        return "Unknown"
    
    if not care_home.current_occupancy:
        return "100%"
    
    availability = ((care_home.capacity - care_home.current_occupancy) / care_home.capacity) * 100
    return f"{max(0, round(availability))}%"

def get_facility_types_from_checkboxes(care_home):
    """Get facility types from checkbox fields"""
    facility_types = []
    if care_home.assisted_living:
        facility_types.append("Assisted Living")
    if care_home.memory_care:
        facility_types.append("Memory Care")
    if care_home.skilled_nursing:
        facility_types.append("Skilled Nursing")
    if care_home.independent_living:
        facility_types.append("Independent Living")
    if care_home.home_care:
        facility_types.append("Home Care")
    if care_home.continuing_care:
        facility_types.append("Continuing Care Retirement Community")
    if care_home.residential_care:
        facility_types.append("Residential Care Home")
    return facility_types

@frappe.whitelist()
def get_care_home_details(care_home_id):
    """Get detailed information about a specific care home"""
    try:
        if not care_home_id:
            return {
                'success': False,
                'message': 'Care home ID is required'
            }
        
        # Check if care home exists
        if not frappe.db.exists("Care Home", care_home_id):
            return {
                'success': False,
                'message': 'Care home not found'
            }
        
        # Get care home details
        care_home = frappe.get_doc("Care Home", care_home_id)
        
        return {
            'success': True,
            'message': {
                'name': care_home.name,
                'care_home_name': care_home.care_home_name,
                'facility_types': get_facility_types_from_checkboxes(care_home),
                'address': care_home.address,
                'city': care_home.city,
                'state': care_home.state,
                'zip_code': care_home.zip_code,
                'phone': care_home.phone,
                'email': care_home.email,
                'website': care_home.website,
                'contact_person': care_home.contact_person,
                'contact_phone': care_home.contact_phone,
                'contact_email': care_home.contact_email,
                'capacity': care_home.capacity,
                'current_occupancy': care_home.current_occupancy,
                'specialized_services': care_home.specialized_services,
                'amenities': care_home.amenities,
                'monthly_rate_min': care_home.monthly_rate_min,
                'monthly_rate_max': care_home.monthly_rate_max,
                'accepts_medicare': care_home.accepts_medicare,
                'accepts_medicaid': care_home.accepts_medicaid,
                'accepts_private_pay': care_home.accepts_private_pay,
                'accepts_insurance': care_home.accepts_insurance,
                'rating': care_home.rating,
                'description': care_home.description,
                'availability': calculate_availability(care_home)
            }
        }
        
    except Exception as e:
        frappe.logger().error(f"Error getting care home details: {str(e)}")
        return {
            'success': False,
            'message': f'Failed to get care home details: {str(e)}'
        } 