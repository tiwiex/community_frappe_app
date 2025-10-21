import frappe
import requests
import json
import datetime
from frappe.utils import now_datetime, get_datetime

def fetch_youtube_videos(api_key=None, channel_ids=None, search_query=None, max_results=10):
    """
    Fetch videos from YouTube API and store them in the database
    
    Args:
        api_key (str): YouTube API key
        channel_ids (list): List of YouTube channel IDs to fetch videos from
        search_query (str): Search query for finding videos
        max_results (int): Maximum number of results to fetch
    """
    if not api_key:
        # Get API key from settings (now a Data field, not Password)
        api_key = frappe.db.get_single_value("One School Settings", "youtube_api_key")
        if not api_key:
            frappe.log_error("YouTube API key not found in settings", "YouTube Fetcher Error")
            return {"status": "error", "message": "YouTube API key not configured"}
    
    # Log the API key (first 5 chars only for security)
    if api_key:
        masked_key = api_key[:5] + "..." if len(api_key) > 5 else "***"
        frappe.log_error(f"Using API key starting with {masked_key}", "YouTube Fetcher Debug")
    
    videos = []
    debug_info = []
    
    # Fetch from specific channels if provided
    if channel_ids:
        for channel_id in channel_ids:
            try:
                debug_info.append(f"Fetching channel: {channel_id}")
                
                # Get channel uploads playlist ID
                channel_response = requests.get(
                    f"https://www.googleapis.com/youtube/v3/channels",
                    params={
                        "part": "contentDetails",
                        "id": channel_id,
                        "key": api_key
                    }
                )
                channel_data = channel_response.json()
                
                # Log the response for debugging - avoid title truncation
                frappe.log_error(f"Channel response status code: {channel_response.status_code}", "YouTube Fetcher Debug")
                if "items" in channel_data:
                    frappe.log_error(f"Channel {channel_id} has {len(channel_data['items'])} items", "YouTube Fetcher Debug")
                else:
                    frappe.log_error(f"Channel {channel_id} has no items", "YouTube Fetcher Debug")
                
                if "error" in channel_data:
                    error_message = channel_data.get("error", {}).get("message", "Unknown error")
                    debug_info.append(f"API Error for channel {channel_id}: {error_message}")
                    frappe.log_error(f"YouTube API Error: {error_message}", "YouTube Fetcher Error")
                    continue
                
                if "items" in channel_data and len(channel_data["items"]) > 0:
                    uploads_playlist_id = channel_data["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
                    debug_info.append(f"Found uploads playlist: {uploads_playlist_id}")
                    
                    # Get videos from uploads playlist
                    playlist_response = requests.get(
                        f"https://www.googleapis.com/youtube/v3/playlistItems",
                        params={
                            "part": "snippet",
                            "playlistId": uploads_playlist_id,
                            "maxResults": max_results,
                            "key": api_key
                        }
                    )
                    playlist_data = playlist_response.json()
                    
                    # Log the response for debugging - avoid title truncation
                    frappe.log_error(f"Playlist response status code: {playlist_response.status_code}", "YouTube Fetcher Debug")
                    if "items" in playlist_data:
                        frappe.log_error(f"Playlist has {len(playlist_data['items'])} videos", "YouTube Fetcher Debug")
                    else:
                        frappe.log_error(f"Playlist has no videos", "YouTube Fetcher Debug")
                    
                    if "error" in playlist_data:
                        error_message = playlist_data.get("error", {}).get("message", "Unknown error")
                        debug_info.append(f"API Error for playlist {uploads_playlist_id}: {error_message}")
                        frappe.log_error(f"YouTube API Error: {error_message}", "YouTube Fetcher Error")
                        continue
                    
                    if "items" in playlist_data:
                        debug_info.append(f"Found {len(playlist_data['items'])} videos in playlist")
                        for item in playlist_data["items"]:
                            video_id = item["snippet"]["resourceId"]["videoId"]
                            videos.append({
                                "video_id": video_id,
                                "title": item["snippet"]["title"],
                                "description": item["snippet"]["description"],
                                "channel_title": item["snippet"]["channelTitle"],
                                "published_date": item["snippet"]["publishedAt"].split("T")[0],
                                "thumbnail_url": item["snippet"]["thumbnails"]["high"]["url"],
                                "category": "Education"  # Default category
                            })
                else:
                    debug_info.append(f"No items found for channel {channel_id}")
            except Exception as e:
                debug_info.append(f"Error fetching videos from channel {channel_id}: {str(e)}")
                frappe.log_error(f"Error fetching videos from channel {channel_id}: {str(e)}", "YouTube Fetcher Error")
    
    # Search for videos if query provided
    if search_query:
        try:
            debug_info.append(f"Searching for: {search_query}")
            
            # Add relevance and education category filter to get better results
            search_response = requests.get(
                f"https://www.googleapis.com/youtube/v3/search",
                params={
                    "part": "snippet",
                    "q": search_query,
                    "type": "video",
                    "maxResults": max_results,
                    "relevanceLanguage": "en",
                    "order": "relevance",
                    "safeSearch": "moderate",
                    "key": api_key
                }
            )
            search_data = search_response.json()
            
            # Log the response for debugging
            frappe.log_error(f"Search response status code: {search_response.status_code}", "YouTube Fetcher Debug")
            if "items" in search_data:
                frappe.log_error(f"Search found {len(search_data['items'])} videos", "YouTube Fetcher Debug")
            else:
                frappe.log_error(f"Search found no videos", "YouTube Fetcher Debug")
            
            if "error" in search_data:
                error_message = search_data.get("error", {}).get("message", "Unknown error")
                debug_info.append(f"API Error for search '{search_query}': {error_message}")
                frappe.log_error(f"YouTube API Error: {error_message}", "YouTube Fetcher Error")
            elif "items" in search_data:
                debug_info.append(f"Found {len(search_data['items'])} videos for search '{search_query}'")
                
                # Determine category based on search query
                category = "Education"
                if "ngo" in search_query.lower() or "charity" in search_query.lower():
                    category = "NGO"
                elif "africa" in search_query.lower():
                    category = "Africa"
                elif "school" in search_query.lower() or "development" in search_query.lower():
                    category = "School Development"
                elif "technology" in search_query.lower():
                    category = "Technology"
                
                for item in search_data["items"]:
                    video_id = item["id"]["videoId"]
                    videos.append({
                        "video_id": video_id,
                        "title": item["snippet"]["title"],
                        "description": item["snippet"]["description"],
                        "channel_title": item["snippet"]["channelTitle"],
                        "published_date": item["snippet"]["publishedAt"].split("T")[0],
                        "thumbnail_url": item["snippet"]["thumbnails"]["high"]["url"],
                        "category": category
                    })
            else:
                debug_info.append(f"No items found for search '{search_query}'")
        except Exception as e:
            debug_info.append(f"Error searching videos with query {search_query}: {str(e)}")
            frappe.log_error(f"Error searching videos with query {search_query}: {str(e)}", "YouTube Fetcher Error")
    
    # Save videos to database
    count = 0
    for video in videos:
        try:
            if not frappe.db.exists("YouTube Video", video["video_id"]):
                doc = frappe.new_doc("YouTube Video")
                doc.update(video)
                doc.insert(ignore_permissions=True)
                count += 1
            else:
                # Update existing record
                doc = frappe.get_doc("YouTube Video", video["video_id"])
                doc.update(video)
                doc.save(ignore_permissions=True)
        except Exception as e:
            debug_info.append(f"Error saving video {video['video_id']}: {str(e)}")
            frappe.log_error(f"Error saving video {video['video_id']}: {str(e)}", "YouTube Fetcher Error")
    
    frappe.db.commit()
    
    # Log all debug info
    frappe.log_error("\n".join(debug_info), "YouTube Fetcher Debug Summary")
    
    return {
        "status": "success", 
        "message": f"Fetched {count} new videos, updated {len(videos) - count} existing videos",
        "debug": debug_info
    }

@frappe.whitelist(allow_guest=False)
def fetch_videos_for_africa_education():
    """Fetch videos related to education in Africa"""
    # More specific search queries for better results
    search_queries = [
        "Nigeria schools NGO",
        "education in Africa",
        "African schools NGO",
        "school development Africa",
        "education technology Africa",
        "African education initiatives",
        "teaching in Africa",
        "African students",
        "school building Africa",
        "education charity Africa",
        "African classroom"
    ]
    
    results = []
    debug_info = []
    
    # Fetch from search queries
    for query in search_queries:
        try:
            debug_info.append(f"Starting search for: {query}")
            query_result = fetch_youtube_videos(search_query=query, max_results=5)
            results.append(query_result)
            if "debug" in query_result:
                debug_info.extend(query_result["debug"])
        except Exception as e:
            debug_info.append(f"Error processing search query '{query}': {str(e)}")
            frappe.log_error(f"Error processing search query '{query}': {str(e)}", "YouTube Fetcher Error")
    
    # Log all debug info
    frappe.log_error("\n".join(debug_info), "YouTube Fetch Summary")
    
    return {"status": "success", "results": results, "debug": debug_info}


@frappe.whitelist(allow_guest=True)
def debug_youtube_api():
    """Test the YouTube API connection and return debug info"""
    api_key = frappe.db.get_single_value("One School Settings", "youtube_api_key")
    if not api_key:
        return {"status": "error", "message": "YouTube API key not configured"}
    
    # Test a simple API call
    try:
        # Try to get info about a popular channel
        response = requests.get(
            "https://www.googleapis.com/youtube/v3/channels",
            params={
                "part": "snippet",
                "id": "UC_x5XG1OV2P6uZZ5FSM9Ttw",  # Google Developers channel
                "key": api_key
            }
        )
        data = response.json()
        
        # Check for errors
        if "error" in data:
            error_message = data.get("error", {}).get("message", "Unknown error")
            error_reason = data.get("error", {}).get("errors", [{}])[0].get("reason", "unknown")
            return {
                "status": "error", 
                "message": f"API Error: {error_message}",
                "reason": error_reason,
                "response": data
            }
        
        # If successful, return basic info
        return {
            "status": "success",
            "message": "YouTube API connection successful",
            "quota_used": 1,  # This call uses 1 quota unit
            "channel_found": "items" in data and len(data["items"]) > 0,
            "response_sample": json.dumps(data)[:500] + "..."
        }
    except Exception as e:
        return {"status": "error", "message": f"Connection error: {str(e)}"}

@frappe.whitelist(allow_guest=False)
def add_video_by_id(video_id, category=None):
    """Add a specific YouTube video by ID"""
    api_key = frappe.db.get_single_value("One School Settings", "youtube_api_key")
    if not api_key:
        return {"status": "error", "message": "YouTube API key not configured"}
    
    try:
        # Get video details
        response = requests.get(
            f"https://www.googleapis.com/youtube/v3/videos",
            params={
                "part": "snippet",
                "id": video_id,
                "key": api_key
            }
        )
        data = response.json()
        
        if "error" in data:
            error_message = data.get("error", {}).get("message", "Unknown error")
            return {"status": "error", "message": f"API Error: {error_message}"}
        
        if "items" in data and len(data["items"]) > 0:
            snippet = data["items"][0]["snippet"]
            
            # Create video object
            video = {
                "video_id": video_id,
                "title": snippet["title"],
                "description": snippet["description"],
                "channel_title": snippet["channelTitle"],
                "published_date": snippet["publishedAt"].split("T")[0],
                "thumbnail_url": snippet["thumbnails"]["high"]["url"],
                "category": category or "Education"
            }
            
            # Save to database
            if not frappe.db.exists("YouTube Video", video_id):
                doc = frappe.new_doc("YouTube Video")
                doc.update(video)
                doc.insert(ignore_permissions=True)
                frappe.db.commit()
                return {"status": "success", "message": f"Added video: {snippet['title']}"}
            else:
                doc = frappe.get_doc("YouTube Video", video_id)
                doc.update(video)
                doc.save(ignore_permissions=True)
                frappe.db.commit()
                return {"status": "success", "message": f"Updated video: {snippet['title']}"}
        else:
            return {"status": "error", "message": "Video not found"}
    except Exception as e:
        return {"status": "error", "message": f"Error: {str(e)}"}
