---
vault_path: "Data Engineering/06 - APIs/Reddit API (PRAW).md"
tags: [api, reddit, youtube, threads, social-media, praw, python]
---

# Social Media APIs — Reddit, YouTube, Threads

## Platform Comparison

| Platform    | Library / Method         | Cost            | Approval? | Best For                          |
|-------------|--------------------------|-----------------|-----------|-----------------------------------|
| Reddit      | PRAW (`pip install praw`) | Free            | No (2 min) | Trending topics, community data   |
| YouTube     | google-api-python-client  | Free (10k/day)  | No (5 min) | Video stats, engagement trends    |
| Threads     | `requests` + Meta OAuth  | Free            | Yes (public) | Brand monitoring, own account   |
| Twitter/X   | tweepy / requests         | $100+/month     | No        | Not recommended for learning      |
| Instagram   | Graph API                 | Free            | Yes       | Skip for now                      |
| TikTok      | Research API              | Free            | Yes       | Skip for now                      |

---

## Reddit API Setup (PRAW)

### Registration Steps

1. Go to <https://www.reddit.com/prefs/apps>
2. Click **Create App** → select type: **script**
3. Fill in: name, description, redirect URI = `http://localhost:8080`
4. Copy **client_id** (below app name) and **client_secret**
5. `pip3 install praw`

### Credential Pattern

```python
import os, praw

reddit = praw.Reddit(
    client_id=os.environ.get("REDDIT_CLIENT_ID", "YOUR_CLIENT_ID"),
    client_secret=os.environ.get("REDDIT_CLIENT_SECRET", "YOUR_CLIENT_SECRET"),
    user_agent="my-crawler/1.0 by YOUR_USERNAME",
)
```

### PRAW Feed Methods

| Method                              | Description                        |
|-------------------------------------|------------------------------------|
| `subreddit.hot(limit=N)`            | Trending posts (default front page) |
| `subreddit.new(limit=N)`            | Newest posts first                  |
| `subreddit.top(time_filter="week")` | Top posts for a time window         |
| `subreddit.rising(limit=N)`         | Posts gaining momentum fast         |

Time filter options: `"hour"`, `"day"`, `"week"`, `"month"`, `"year"`, `"all"`

### Post Fields

```python
for post in reddit.subreddit("technology").hot(limit=100):
    post.title           # str
    post.score           # int (upvotes - downvotes)
    post.upvote_ratio    # float, e.g. 0.95
    post.num_comments    # int
    post.url             # str
    post.author          # Redditor object → str(post.author)
    post.created_utc     # float (Unix timestamp)
    post.subreddit       # Subreddit object → str(post.subreddit)
    post.flair_text      # str or None
```

Convert timestamp:
```python
from datetime import datetime
created = datetime.fromtimestamp(post.created_utc)
```

### Error Handling

```python
import prawcore.exceptions

try:
    posts = list(reddit.subreddit("technology").hot(limit=10))
except prawcore.exceptions.ResponseException as e:
    print(f"API error (check credentials): {e}")
except prawcore.exceptions.OAuthException as e:
    print(f"Auth error: {e}")
```

---

## YouTube Data API v3 Setup

### Registration Steps

1. Go to <https://console.cloud.google.com>
2. Create a new project (top-left dropdown → "New Project")
3. Search "YouTube Data API v3" → Enable
4. Go to **APIs & Services → Credentials → Create Credentials → API Key**
5. Copy the key; optionally restrict it to YouTube Data API v3
6. `pip3 install google-api-python-client`

### Build the Client

```python
from googleapiclient.discovery import build
import os

youtube = build("youtube", "v3", developerKey=os.environ.get("YOUTUBE_API_KEY", "YOUR_KEY"))
```

### Key Endpoints

| Endpoint                  | Quota Cost | Returns                              |
|---------------------------|------------|--------------------------------------|
| `search().list()`         | 100 units  | Video IDs, titles, channel names     |
| `videos().list()`         | 1 unit     | Stats for given video IDs            |
| `channels().list()`       | 1 unit     | Channel subscriber/view counts       |
| `commentThreads().list()` | 1 unit     | Top-level comments on a video        |

### Search + Stats Pattern

```python
# 1. Search for videos
search_resp = youtube.search().list(
    q="your topic",
    part="snippet",
    maxResults=10,
    type="video",
    order="relevance",   # or "viewCount", "date", "rating"
).execute()

video_ids = [item["id"]["videoId"] for item in search_resp["items"]]

# 2. Batch-fetch statistics (costs only 1 unit total)
stats_resp = youtube.videos().list(
    id=",".join(video_ids),
    part="statistics",
).execute()

# 3. Build lookup
stats_by_id = {item["id"]: item["statistics"] for item in stats_resp["items"]}

# 4. Extract fields
for item in search_resp["items"]:
    vid_id = item["id"]["videoId"]
    stats = stats_by_id.get(vid_id, {})
    views    = int(stats.get("viewCount", 0))
    likes    = int(stats.get("likeCount", 0))
    comments = int(stats.get("commentCount", 0))
```

### Free Quota

- **10,000 units/day** on the free tier
- Search = 100 units per call; stats = 1 unit per call
- ~90 searches/day for free; more than enough for learning projects

---

## Threads API Overview

### Access Levels

| Level              | Requires                             | Timeline    |
|--------------------|--------------------------------------|-------------|
| Own account data   | Meta Developer app + access token    | Immediate   |
| Public data        | App review by Meta                   | Days–weeks  |

### Setup (Own Account)

1. <https://developers.facebook.com> → Create App → Business
2. Add Product → **Threads API**
3. Tools → **Threads Graph API Explorer**
4. Generate User Access Token with: `threads_basic`, `threads_read_engagement`
5. `export THREADS_ACCESS_TOKEN="your_token"`

### Base URL and Request Pattern

```python
import requests, os

BASE_URL = "https://graph.threads.net/v1.0"
headers = {"Authorization": f"Bearer {os.environ.get('THREADS_ACCESS_TOKEN')}"}

# List your posts
resp = requests.get(
    f"{BASE_URL}/{user_id}/threads",
    headers=headers,
    params={"fields": "id,text,timestamp,like_count,replies_count", "limit": 10},
    timeout=10,
)
posts = resp.json().get("data", [])
```

### Key Endpoints

| Endpoint                   | Description                          |
|----------------------------|--------------------------------------|
| `GET /{user-id}/threads`   | List user's posts                    |
| `GET /{media-id}`          | Single post details                  |
| `GET /{media-id}/insights` | Engagement metrics (views, likes…)   |
| `GET /{media-id}/replies`  | Direct replies to a post             |
| `GET /{media-id}/conversation` | Full nested reply tree           |

### Response Fields per Post

```
id, text, timestamp, media_type (TEXT/IMAGE/VIDEO),
permalink, is_quote_post, like_count, replies_count, repost_count
```

---

## Related Files

- `lessons/09_social_media/00_overview.py` — platform comparison reference
- `lessons/09_social_media/01_reddit_setup.py` — PRAW connection + hot posts
- `lessons/09_social_media/02_reddit_analysis.py` — 100 posts → CSV → pandas analysis
- `lessons/09_social_media/03_youtube_setup.py` — search + batch stats
- `lessons/09_social_media/04_threads_intro.py` — Threads API reference + code templates
