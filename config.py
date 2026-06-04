# =============================================================================
# config.py — Fill in your API keys and credentials here
# =============================================================================
# This is the ONLY file you need to edit to unlock the API-based lessons.
# Each section tells you exactly where to get the key and what to paste in.
# =============================================================================

# -----------------------------------------------------------------------------
# Phase 8 — NewsAPI
# Get your free key at: https://newsapi.org/  (register → copy API key)
# -----------------------------------------------------------------------------
NEWS_API_KEY = "YOUR_NEWS_API_KEY"

# -----------------------------------------------------------------------------
# Phase 9 — Reddit
# Steps:
#   1. Go to https://www.reddit.com/prefs/apps
#   2. Click "Create App" → choose type "script"
#   3. Fill in any name, redirect URI = http://localhost:8080
#   4. Copy client_id (below the app name) and client_secret
#   5. Replace YOUR_REDDIT_USERNAME with your Reddit username
# -----------------------------------------------------------------------------
REDDIT_CLIENT_ID     = "YOUR_REDDIT_CLIENT_ID"
REDDIT_CLIENT_SECRET = "YOUR_REDDIT_CLIENT_SECRET"
REDDIT_USER_AGENT    = "zlp-crawl/1.0 by YOUR_REDDIT_USERNAME"

# -----------------------------------------------------------------------------
# Phase 9 — YouTube Data API
# Steps:
#   1. Go to https://console.cloud.google.com/
#   2. Create a new project
#   3. Enable "YouTube Data API v3"
#   4. Create credentials → API Key → copy it
# -----------------------------------------------------------------------------
YOUTUBE_API_KEY = "YOUR_YOUTUBE_API_KEY"

# -----------------------------------------------------------------------------
# Phase 9 — Threads
# Steps:
#   1. Go to https://developers.facebook.com/ → create an app
#   2. Add the "Threads API" product
#   3. Generate a user access token
#   4. Find your numeric Threads user ID
# -----------------------------------------------------------------------------
THREADS_ACCESS_TOKEN = "YOUR_THREADS_ACCESS_TOKEN"
THREADS_USER_ID      = "YOUR_THREADS_USER_ID"

# -----------------------------------------------------------------------------
# Phase 10 — Jira
# Steps:
#   1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
#   2. Click "Create API token" → copy it
#   3. Replace with your company's Jira URL and your login email
# -----------------------------------------------------------------------------
JIRA_URL       = "https://yourcompany.atlassian.net"
JIRA_EMAIL     = "you@yourcompany.com"
JIRA_API_TOKEN = "YOUR_JIRA_API_TOKEN"

# -----------------------------------------------------------------------------
# Phase 11 — Anthropic (Claude API)
# Steps:
#   1. Go to https://console.anthropic.com/
#   2. Create an API key → copy it
# -----------------------------------------------------------------------------
ANTHROPIC_API_KEY = "YOUR_ANTHROPIC_API_KEY"
