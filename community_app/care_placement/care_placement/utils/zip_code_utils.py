import frappe
import requests
import json
from frappe.utils import now_datetime

# Cache for ZIP code coordinates to avoid repeated API calls
ZIP_CACHE = {}

def get_zip_code_coordinates(zip_code):
    """
    Get coordinates for a ZIP code using Google Maps Geocoding API
    Falls back to a simple mapping for common ZIP codes
    """
    if not zip_code:
        return None
    
    # Check cache first
    if zip_code in ZIP_CACHE:
        return ZIP_CACHE[zip_code]
    
    # Try Google Maps API first
    coords = get_coordinates_from_google_maps(zip_code)
    
    if not coords:
        # Fallback to simple mapping
        coords = get_coordinates_from_mapping(zip_code)
    
    # Cache the result
    if coords:
        ZIP_CACHE[zip_code] = coords
    
    return coords

def get_coordinates_from_google_maps(zip_code):
    """
    Get coordinates using Google Maps Geocoding API
    Requires Google Maps API key to be configured
    """
    try:
        # Get API key from Frappe settings
        api_key = frappe.conf.get('google_maps_api_key')
        if not api_key:
            return None
        
        # Make API request
        url = f"https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            'address': f"{zip_code}, USA",
            'key': api_key
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if data['status'] == 'OK' and data['results']:
            location = data['results'][0]['geometry']['location']
            return (location['lat'], location['lng'])
        
        return None
        
    except Exception as e:
        frappe.logger().error(f"Error getting coordinates from Google Maps: {str(e)}")
        return None

def get_coordinates_from_mapping(zip_code):
    """
    Fallback mapping for common ZIP codes
    This is a simplified mapping - in production, you'd want a comprehensive database
    """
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
    }
    
    return zip_mappings.get(zip_code)

def calculate_distance_between_zip_codes(zip1, zip2):
    """
    Calculate distance between two ZIP codes
    """
    from math import radians, cos, sin, asin, sqrt
    
    coords1 = get_zip_code_coordinates(zip1)
    coords2 = get_zip_code_coordinates(zip2)
    
    if not coords1 or not coords2:
        return None
    
    lat1, lon1 = coords1
    lat2, lon2 = coords2
    
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    
    # Earth's radius in miles
    r = 3956
    
    return c * r

def get_zip_code_info(zip_code):
    """
    Get additional information about a ZIP code
    """
    try:
        # This could be enhanced with a ZIP code database
        # For now, return basic info
        return {
            'zip_code': zip_code,
            'coordinates': get_zip_code_coordinates(zip_code),
            'is_valid': bool(get_zip_code_coordinates(zip_code))
        }
    except Exception as e:
        frappe.logger().error(f"Error getting ZIP code info: {str(e)}")
        return {
            'zip_code': zip_code,
            'coordinates': None,
            'is_valid': False
        }

def validate_zip_code(zip_code):
    """
    Basic ZIP code validation
    """
    if not zip_code:
        return False
    
    # Remove any non-digit characters
    clean_zip = ''.join(filter(str.isdigit, str(zip_code)))
    
    # Check if it's a valid US ZIP code format
    if len(clean_zip) == 5:
        return True
    elif len(clean_zip) == 9:  # ZIP+4 format
        return True
    
    return False 