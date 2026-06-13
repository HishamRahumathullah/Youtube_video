import requests
import os

def get_stock_media(query, media_type="videos", per_page=5):
    PEXELS_KEY = os.getenv("PEXELS_API_KEY")
    if not PEXELS_KEY:
        print("Warning: PEXELS_API_KEY not set.")
        return []

    endpoint = f"https://api.pexels.com/{media_type}/search"
    headers = {"Authorization": PEXELS_KEY}
    params = {
        "query": query,
        "per_page": per_page,
        "orientation": "landscape"
    }

    try:
        response = requests.get(endpoint, headers=headers, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        if media_type == "videos":
            return [v["video_files"][0]["link"] for v in data.get("videos", []) if v.get("video_files")]
        else:
            return [p["src"]["original"] for p in data.get("photos", [])]
    except Exception as e:
        print(f"Error fetching from Pexels: {e}")
        return []
