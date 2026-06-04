"""
Lesson 09-04: Threads API Introduction
========================================
This file is a REFERENCE + minimal code skeleton — no credentials needed to read it.
The Threads API uses standard HTTP requests (the `requests` library), so there is
no special SDK to install.

ABOUT THE THREADS API
----------------------
- Launched    : June 2023 (developer beta), general availability 2024
- Base URL    : https://graph.threads.net/v1.0/
- Auth type   : OAuth 2.0 (access tokens from Meta Developer portal)
- Library     : plain `requests` — no extra package needed beyond what you already have
- Cost        : Free

TWO LEVELS OF ACCESS
---------------------
1. Own account data (available immediately):
     - Create a Meta Developer account at https://developers.facebook.com
     - Create a new app → add the "Threads API" product
     - Generate a short-lived or long-lived access token for your account
     - You can immediately read and post to YOUR OWN Threads account

2. Public / other users' data (requires app review):
     - Submit your app for Meta's review process
     - Describe your use case (moderation, research, analytics, etc.)
     - Review takes days to weeks; approval is not guaranteed
     - After approval: access public posts, search, and insights for any user

SETUP STEPS FOR OWN ACCOUNT DATA
----------------------------------
Step 1: Go to https://developers.facebook.com and log in.
Step 2: Click "My Apps" → "Create App" → choose "Other" → "Business".
Step 3: In your app dashboard, click "Add Product" → find "Threads API" → click "Set Up".
Step 4: Go to Tools → "Threads Graph API Explorer".
Step 5: Generate a User Access Token. Select permissions:
          threads_basic, threads_content_publish, threads_read_engagement
Step 6: Copy the token. It expires in ~60 days (use token refresh for long-running scripts).
Step 7: Set as environment variable:
          export THREADS_ACCESS_TOKEN="your_token_here"
          export THREADS_USER_ID="your_numeric_user_id"   # shown in the explorer

KEY ENDPOINTS
--------------
  GET /{user-id}/threads
      → List all posts (threads) by a user
      → Fields: id, text, timestamp, media_type, permalink, is_quote_post

  GET /{media-id}
      → Get full details of a single post
      → Fields: id, text, timestamp, media_type, permalink, like_count, replies_count

  GET /{media-id}/insights
      → Engagement metrics for a specific post
      → Metrics: views, likes, replies, reposts, quotes, follows

  GET /{media-id}/replies
      → Replies to a post (one level deep)
      → Fields: id, text, timestamp, username

  GET /{media-id}/conversation
      → Full reply tree (all nested replies)

  POST /{user-id}/threads
      → Create a new post (requires threads_content_publish permission)

RESPONSE FIELDS (per post object)
-----------------------------------
  id            : unique post identifier (string)
  text          : post text content
  timestamp     : ISO 8601 datetime string, e.g. "2024-06-01T10:30:00+0000"
  media_type    : "TEXT", "IMAGE", "VIDEO", "CAROUSEL_ALBUM"
  permalink     : public URL to the post on threads.net
  is_quote_post : boolean — true if this is a quote-repost
  like_count    : number of likes
  replies_count : number of direct replies
"""

import requests
from config import THREADS_ACCESS_TOKEN, THREADS_USER_ID

# =============================================================================
# CREDENTIALS — fill in THREADS_ACCESS_TOKEN and THREADS_USER_ID in config.py
# =============================================================================

BASE_URL = "https://graph.threads.net/v1.0"

# Authorization header used on every request
# The Bearer token tells the API who you are and what permissions you have.
headers = {
    "Authorization": f"Bearer {THREADS_ACCESS_TOKEN}",
}

# =============================================================================
# EXAMPLE 1: Fetch your own posts
# =============================================================================

# Uncomment and run this block after setting up your credentials.

# url = f"{BASE_URL}/{THREADS_USER_ID}/threads"
# params = {
#     "fields": "id,text,timestamp,media_type,permalink,like_count,replies_count",
#     "limit": 10,
# }
#
# response = requests.get(url, headers=headers, params=params, timeout=10)
# response.raise_for_status()
# data = response.json()
#
# posts = data.get("data", [])
# print(f"Your last {len(posts)} posts:\n")
# for post in posts:
#     date = post.get("timestamp", "")[:10]
#     text_preview = post.get("text", "")[:60]
#     print(f"  [{date}] likes={post.get('like_count', 0)}  replies={post.get('replies_count', 0)}")
#     print(f"           {text_preview}")

# =============================================================================
# EXAMPLE 2: Fetch insights for a specific post
# =============================================================================

# Replace MEDIA_ID with the "id" value from one of your posts above.

# MEDIA_ID = "YOUR_MEDIA_ID"
# url = f"{BASE_URL}/{MEDIA_ID}/insights"
# params = {
#     "metric": "views,likes,replies,reposts,quotes,follows",
# }
#
# response = requests.get(url, headers=headers, params=params, timeout=10)
# response.raise_for_status()
# insights = response.json()
#
# print("Post insights:")
# for metric in insights.get("data", []):
#     print(f"  {metric['name']}: {metric['values'][0]['value']}")

# =============================================================================
# EXAMPLE 3: Fetch replies to a post
# =============================================================================

# MEDIA_ID = "YOUR_MEDIA_ID"
# url = f"{BASE_URL}/{MEDIA_ID}/replies"
# params = {
#     "fields": "id,text,timestamp,username",
# }
#
# response = requests.get(url, headers=headers, params=params, timeout=10)
# response.raise_for_status()
# replies = response.json()
#
# print(f"Replies ({len(replies.get('data', []))}):")
# for reply in replies.get("data", []):
#     print(f"  @{reply.get('username', 'unknown')} [{reply.get('timestamp', '')[:10]}]: {reply.get('text', '')}")

# =============================================================================
# MAIN — print a helpful message when run directly
# =============================================================================

def main():
    print("Threads API Reference File")
    print("-" * 40)
    print("This file contains code templates for the Threads API.")
    print("To use them:")
    print("  1. Follow the setup steps in the docstring above.")
    print("  2. Set THREADS_ACCESS_TOKEN and THREADS_USER_ID as environment variables.")
    print("  3. Uncomment the example blocks you want to run.")
    print()
    print(f"Base URL : {BASE_URL}")
    print(f"Token set: {'Yes' if not THREADS_ACCESS_TOKEN.startswith('YOUR_') else 'No (fill in config.py)'}")
    print(f"User ID  : {'Set' if THREADS_USER_ID != 'YOUR_USER_ID' else 'Not set'}")


if __name__ == "__main__":
    main()
