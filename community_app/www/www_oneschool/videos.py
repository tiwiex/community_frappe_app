import frappe

def get_context(context):
    # Get featured videos
    context.featured_videos = frappe.get_all(
        'YouTube Video',
        filters={'is_featured': 1},
        fields=['video_id', 'title', 'description', 'channel_title', 
                'published_date', 'thumbnail_url', 'category', 'tags'],
        order_by='published_date desc',
        limit=3
    )
    
    # Get all videos for initial load
    context.videos = frappe.get_all(
        'YouTube Video',
        fields=['video_id', 'title', 'description', 'channel_title', 
                'published_date', 'thumbnail_url', 'category', 'tags'],
        order_by='published_date desc',
        limit=9  # Initial page size
    )
    
    # Get all categories for filter dropdown
    context.categories = frappe.db.sql("""
        SELECT DISTINCT category 
        FROM `tabYouTube Video` 
        WHERE category IS NOT NULL AND category != ''
        ORDER BY category
    """, as_dict=True)
    
    # Add page metadata
    context.metatags = {
        "title": "Educational Videos | One School Initiative",
        "description": "Watch educational videos about schools and education in Africa."
    }
    
    return context
