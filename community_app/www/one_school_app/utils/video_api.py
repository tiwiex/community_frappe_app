import frappe
from frappe import _
import json

@frappe.whitelist(allow_guest=True)
def get_more_videos(page=1, page_size=9, category=None, search_term=None):
    """
    Get more videos for the videos page with pagination and filtering
    
    Args:
        page (int): Page number
        page_size (int): Number of videos per page
        category (str): Filter by category
        search_term (str): Search in title and description
    """
    try:
        # Log the incoming request parameters
        frappe.log_error(
            f"Request params: page={page}, page_size={page_size}, category={category}, search_term={search_term}",
            "Video API Request"
        )
        
        # Convert parameters to appropriate types
        try:
            page = int(page)
            page_size = int(page_size)
        except (ValueError, TypeError):
            frappe.log_error(f"Invalid page or page_size: page={page}, page_size={page_size}", "Video API Error")
            page = 1
            page_size = 9
        
        # Calculate offset
        offset = (page - 1) * page_size
        
        # Build values for query
        values = {
            "page_size": page_size,
            "offset": offset
        }
        
        # Build query
        query = """
            SELECT 
                video_id, title, description, channel_title, 
                published_date, thumbnail_url, category, tags
            FROM `tabYouTube Video`
            WHERE 1=1
        """
        
        # Add category filter if provided
        if category and category.strip():
            query += " AND category = %(category)s"
            values["category"] = category.strip()
        
        # Add search condition if provided
        if search_term and search_term.strip():
            search_term_value = f"%{search_term.strip()}%"
            query += """
                AND (
                    `tabYouTube Video`.title LIKE %(search_term)s
                    OR `tabYouTube Video`.description LIKE %(search_term)s
                )
            """
            values["search_term"] = search_term_value
        
        # Add order by and limit
        query += """
            ORDER BY published_date DESC
            LIMIT %(page_size)s OFFSET %(offset)s
        """
        
        # Log the query for debugging
        frappe.log_error(f"Video API Query: {query}\nValues: {values}", "Video API Debug")
        
        # Execute query
        videos = frappe.db.sql(
            query,
            values,
            as_dict=True
        )
        
        # Log the results for debugging
        frappe.log_error(f"Video API Results: Found {len(videos)} videos", "Video API Debug")
        
        # Return the videos
        result = {"videos": videos}
        frappe.log_error(f"Returning {len(videos)} videos", "Video API Response")
        return result
    
    except Exception as e:
        frappe.log_error(f"Error fetching videos: {str(e)}", "Video API Error")
        import traceback
        frappe.log_error(f"Traceback: {traceback.format_exc()}", "Video API Error")
        return {"error": str(e), "videos": []}

@frappe.whitelist(allow_guest=True)
def test_video_api():
    """
    Test function to verify the API is working correctly
    """
    try:
        # Get total count of videos
        total_count = frappe.db.count('YouTube Video')
        
        # Get first page of videos
        videos = frappe.get_all(
            'YouTube Video',
            fields=['video_id', 'title'],
            order_by='published_date desc',
            limit=5
        )
        
        return {
            "success": True,
            "total_count": total_count,
            "sample_videos": videos
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
