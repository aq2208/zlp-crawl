"""
Lesson 09-03: YouTube Data API v3 Setup
=========================================
The YouTube Data API v3 is part of Google Cloud. The free quota is generous:
10,000 units/day. A search request costs 100 units. A video stats request
costs 1 unit. You can easily do dozens of queries per day for free.

SETUP STEPS (do this once — takes ~5 minutes)
----------------------------------------------
Step 1: Go to https://console.cloud.google.com
        Sign in with your Google account.

Step 2: Create a new project:
          - Click the project dropdown (top-left, next to "Google Cloud" logo)
          - Click "New Project"
          - Name it something like "youtube-crawler"
          - Click "Create"

Step 3: Enable YouTube Data API v3:
          - In the search bar, type "YouTube Data API v3"
          - Click on the result
          - Click "Enable"

Step 4: Create an API key:
          - Go to "APIs & Services" → "Credentials" (left sidebar)
          - Click "+ Create Credentials" → "API key"
          - Copy the API key that appears
          - (Optional but recommended) click "Restrict Key" → limit to YouTube Data API v3

Step 5: Install the client library:
          pip3 install google-api-python-client

Step 6: Set your API key as an environment variable:
          export YOUTUBE_API_KEY="your_api_key_here"

        OR replace the placeholder string in this file directly.

Step 7: Run this file:
          python3 03_youtube_setup.py
"""

from datetime import datetime
from config import YOUTUBE_API_KEY

# =============================================================================
# CREDENTIALS — fill in YOUTUBE_API_KEY in config.py (project root)
# =============================================================================

# =============================================================================
# BUILD THE YOUTUBE SERVICE CLIENT
# =============================================================================

# googleapiclient.discovery.build() creates a service object from the API name,
# version, and your credentials. This single object has methods for every
# endpoint in the YouTube Data API.
from googleapiclient.discovery import build

youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

# =============================================================================
# SEARCH FOR VIDEOS ON A TOPIC
# =============================================================================

SEARCH_QUERY = "python programming tutorial"  # change to any topic

print(f'Searching YouTube for: "{SEARCH_QUERY}"\n')

# youtube.search().list() costs 100 quota units per call.
# part="snippet" returns title, channel, description, published date.
# type="video" excludes channels and playlists from results.
search_response = youtube.search().list(
    q=SEARCH_QUERY,
    part="snippet",
    maxResults=10,
    type="video",
    order="relevance",          # alternatives: "date", "viewCount", "rating"
).execute()

# The response is a dict. "items" is a list of search result objects.
# Each item has: kind, etag, id (with videoId), snippet
search_results = search_response.get("items", [])

print(f"Found {len(search_results)} results.\n")

# ── Collect video IDs so we can batch-fetch statistics ────────────────────────
video_ids = [item["id"]["videoId"] for item in search_results]

# =============================================================================
# FETCH VIDEO STATISTICS FOR ALL RESULTS IN ONE REQUEST
# =============================================================================

# youtube.videos().list() costs 1 quota unit per call, regardless of how many
# IDs you pass. Passing comma-separated IDs is the efficient approach.
# part="statistics" gives view_count, like_count, comment_count, favorite_count.
stats_response = youtube.videos().list(
    id=",".join(video_ids),
    part="statistics",
).execute()

# Build a lookup dict: {video_id: statistics_dict}
stats_by_id = {
    item["id"]: item.get("statistics", {})
    for item in stats_response.get("items", [])
}

# =============================================================================
# DISPLAY RESULTS
# =============================================================================

print(f"{'Views':<12} {'Likes':<10} {'Comments':<10} Title / Channel")
print("-" * 90)

for item in search_results:
    video_id = item["id"]["videoId"]
    snippet = item["snippet"]
    stats = stats_by_id.get(video_id, {})

    title = snippet.get("title", "N/A")
    channel = snippet.get("channelTitle", "N/A")

    # published_at is an ISO 8601 string like "2024-03-15T10:30:00Z"
    published_raw = snippet.get("publishedAt", "")
    published = published_raw[:10] if published_raw else "N/A"   # keep YYYY-MM-DD

    # Statistics are returned as strings — convert to int for display
    views = int(stats.get("viewCount", 0))
    likes = int(stats.get("likeCount", 0))
    comments = int(stats.get("commentCount", 0))

    short_title = title[:45] + "…" if len(title) > 45 else title
    short_channel = channel[:20] + "…" if len(channel) > 20 else channel

    print(f"{views:<12,} {likes:<10,} {comments:<10,} {short_title}  [{short_channel}]  {published}")

# =============================================================================
# SHOW FULL DETAILS FOR THE FIRST RESULT
# =============================================================================

if search_results:
    first = search_results[0]
    first_id = first["id"]["videoId"]
    first_stats = stats_by_id.get(first_id, {})
    first_snippet = first["snippet"]

    print("\n--- Full details for result #1 ---")
    print(f"  title       : {first_snippet.get('title')}")
    print(f"  video_id    : {first_id}")
    print(f"  channel     : {first_snippet.get('channelTitle')}")
    print(f"  published   : {first_snippet.get('publishedAt', '')[:10]}")
    print(f"  views       : {int(first_stats.get('viewCount', 0)):,}")
    print(f"  likes       : {int(first_stats.get('likeCount', 0)):,}")
    print(f"  comments    : {int(first_stats.get('commentCount', 0)):,}")
    print(f"  watch URL   : https://www.youtube.com/watch?v={first_id}")

print("\nDone. Quota used: ~101 units (100 for search + 1 for stats).")
