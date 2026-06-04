# =============================================================================
# Lesson 09-00: Social Media API Landscape
# =============================================================================
# This file is a REFERENCE SHEET — no runnable code.
# Read through it before starting the hands-on lessons.
# =============================================================================


# =============================================================================
# PLATFORM COMPARISON
# =============================================================================
#
#  Platform       | Access         | Cost          | Approval needed?
#  ---------------|----------------|---------------|------------------------
#  Reddit          | PRAW library   | Free          | No (instant, 2 min)
#  YouTube         | Google Cloud   | Free quota    | No (instant, ~5 min)
#  Threads         | Meta Developer | Free          | Yes (for public data)
#  Twitter / X     | Twitter API v2 | $100+/month   | No, but expensive
#  Instagram       | Graph API      | Free          | Yes (app review)
#  TikTok          | Research API   | Free          | Yes (restricted)
#
# Recommendation for this course: START with Reddit and YouTube.
# Both are free, instant, and return rich structured data.
# =============================================================================


# =============================================================================
# REDDIT
# =============================================================================
#
# Library   : PRAW (Python Reddit API Wrapper)  —  pip3 install praw
# Auth type : OAuth2 client credentials (no user login required for reading)
# Cost      : Free. No credit card. No waitlist.
# Setup     : Register a "script" app at https://www.reddit.com/prefs/apps
#             Takes about 2 minutes.
#
# What you get back:
#   - Post title, URL, score (upvotes - downvotes), upvote ratio
#   - Number of comments, author, subreddit
#   - Created timestamp (Unix epoch → convert with datetime.fromtimestamp())
#   - Flair, awards, cross-post data
#
# Subreddit feeds available via PRAW:
#   .hot(limit=N)       — current trending posts (default sort on the site)
#   .new(limit=N)       — newest posts first
#   .top(time_filter)   — top posts of "day" / "week" / "month" / "year" / "all"
#   .rising(limit=N)    — posts gaining momentum quickly
#
# Rate limit : ~60 requests/minute (enforced by PRAW automatically)
# Best for   : trending topics, community discussions, sentiment analysis,
#              tracking how a topic evolves over time across subreddits
#
# Example subreddits worth crawling:
#   r/technology, r/programming, r/MachineLearning, r/datascience,
#   r/worldnews, r/science, r/AskReddit, r/learnpython
# =============================================================================


# =============================================================================
# YOUTUBE
# =============================================================================
#
# API name  : YouTube Data API v3
# Library   : google-api-python-client  —  pip3 install google-api-python-client
# Auth type : API Key (for public read-only data — no OAuth needed)
# Cost      : Free tier = 10,000 units/day
#             Search costs 100 units. Video stats cost 1 unit each.
#             You can comfortably run dozens of queries per day for free.
# Setup     : Create a project at https://console.cloud.google.com,
#             enable YouTube Data API v3, create an API key. ~5 minutes.
#
# What you get back:
#   - Video: title, description, published date, channel name
#   - Statistics: view_count, like_count, comment_count, favorite_count
#   - Channel: subscriber_count, video_count, total_views
#   - Search results: ranked list of videos matching a query
#
# Key resources:
#   search().list()     — find videos by keyword, category, date range
#   videos().list()     — fetch full stats for specific video IDs
#   channels().list()   — get channel-level statistics
#   commentThreads().list() — fetch top-level comments on a video
#
# Best for : trend analysis, measuring engagement over time,
#            comparing how similar topics perform across channels,
#            tracking view velocity on new uploads
# =============================================================================


# =============================================================================
# THREADS (Meta)
# =============================================================================
#
# API name  : Threads API (released June 2023 / GA 2024)
# Auth type : OAuth 2.0 via Meta Developer app
# Cost      : Free
# Setup     : Create a Meta Developer account at https://developers.facebook.com,
#             create a new app, add the "Threads API" product.
#
# Access levels:
#   Own account data   — available immediately after app creation
#   Other users' data  — requires app review by Meta (submit + wait days/weeks)
#   Public data search — not yet available (as of 2024); requires approval
#
# Base URL : https://graph.threads.net/v1.0/
#
# Key endpoints:
#   GET /{user-id}/threads         — list all posts by a user
#   GET /{media-id}                — get a single post's details
#   GET /{media-id}/insights       — engagement metrics (views, likes, replies, reposts)
#   GET /{media-id}/replies        — replies to a specific post
#   GET /{media-id}/conversation   — full reply tree
#
# Response fields per post:
#   id, text, timestamp, media_type (TEXT / IMAGE / VIDEO),
#   permalink, is_quote_post, like_count, replies_count, repost_count
#
# Best for : brand monitoring, tracking your own account's performance,
#            social listening (once approved), audience engagement patterns
# =============================================================================


# =============================================================================
# TWITTER / X — Why We Skip It
# =============================================================================
#
# As of 2023, the free tier is severely restricted:
#   - Read access    : 1,500 tweets/month (useless for any real analysis)
#   - Basic plan     : $100/month for 10,000 tweets/month read
#   - Pro plan       : $5,000/month
#
# Verdict: Not worth it for a learning project.
#          Use Reddit or YouTube instead — same types of engagement data,
#          free access, and more beginner-friendly libraries.
# =============================================================================


# =============================================================================
# INSTAGRAM & TIKTOK — Why We Skip Them (For Now)
# =============================================================================
#
# Instagram:
#   - Requires a Facebook Business account linked to an Instagram Professional account
#   - App must be submitted for Meta app review before accessing any public data
#   - Graph API access is largely limited to your own business account's data
#   - Barrier: high. Not suitable for a first project.
#
# TikTok:
#   - TikTok Research API exists but access requires approval
#   - Must describe your research use case; academic/research focus preferred
#   - Display API (for embedding videos) is easier but not useful for data work
#   - Barrier: medium-high. Worth revisiting after gaining API experience.
#
# Verdict: Skip both for now.
#          Come back to these after you've built projects with Reddit and YouTube.
# =============================================================================


# =============================================================================
# WHAT TO BUILD WITH SOCIAL MEDIA DATA
# =============================================================================
#
# Beginner projects (Phase 9 covers these):
#   1. Reddit hot posts tracker — scrape r/technology daily, track score trends
#   2. YouTube search analysis  — compare views/likes for a search term over time
#
# Intermediate projects (Phase 11+):
#   3. Sentiment analysis on Reddit comments using a text classifier
#   4. Cross-platform topic comparison: same news story on Reddit vs YouTube
#   5. Subreddit growth tracker: monitor subscriber counts over weeks
#
# Advanced projects:
#   6. Social media dashboard: Streamlit app showing live Reddit + YouTube data
#   7. Threads personal analytics: post your own data and track engagement
# =============================================================================
