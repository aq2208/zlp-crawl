"""
Lesson 09-01: Reddit API Setup with PRAW
=========================================
PRAW (Python Reddit API Wrapper) is the official Python library for Reddit's API.
It handles OAuth, rate limiting, and pagination automatically.

SETUP STEPS (do this once — takes ~2 minutes)
----------------------------------------------
Step 1: Go to https://www.reddit.com/prefs/apps
        (You need a Reddit account. Free to create.)

Step 2: Scroll down and click "Create App" (or "Create Another App").

Step 3: Fill in the form:
          - Name       : my-crawler   (or any name you like)
          - App type   : select "script"   ← important!
          - Description: Data crawling practice
          - Redirect URI: http://localhost:8080   (required but unused for scripts)

Step 4: Click "Create App".

Step 5: You will see your new app listed. Copy two values:
          - client_id     : the short string BELOW the app name (e.g. "aBcDeFgHiJ1234")
          - client_secret : the longer string next to "secret"

Step 6: Install PRAW:
          pip3 install praw

Step 7: Set credentials as environment variables (recommended):
          export REDDIT_CLIENT_ID="your_client_id"
          export REDDIT_CLIENT_SECRET="your_client_secret"

        OR just replace the placeholder strings directly in this file for testing.

Step 8: Run this file:
          python3 01_reddit_setup.py
"""

import praw
import prawcore.exceptions
from datetime import datetime
from config import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT

# =============================================================================
# CREDENTIALS — fill these in config.py (project root)
# =============================================================================

# =============================================================================
# CONNECT TO REDDIT
# =============================================================================

# praw.Reddit() creates an authenticated session using your credentials.
# For "script" apps (read-only, no posting), only client_id, client_secret,
# and user_agent are needed. No username/password required.
reddit = praw.Reddit(
    client_id=REDDIT_CLIENT_ID,
    client_secret=REDDIT_CLIENT_SECRET,
    user_agent=REDDIT_USER_AGENT,
)

# =============================================================================
# FETCH TOP 10 HOT POSTS FROM r/technology
# =============================================================================

SUBREDDIT_NAME = "technology"

print(f"Fetching top 10 hot posts from r/{SUBREDDIT_NAME}...\n")

try:
    subreddit = reddit.subreddit(SUBREDDIT_NAME)

    # .hot() returns a generator of posts sorted by the "hot" algorithm
    # (combines score + recency). limit= caps the number of posts returned.
    posts = list(subreddit.hot(limit=10))

    # ── Print as a table ──────────────────────────────────────────────────────
    print(f"{'Score':<8} {'Comments':<10} {'Date':<12} Title")
    print("-" * 90)

    for post in posts:
        # post.created_utc is a Unix timestamp (seconds since 1970-01-01 UTC)
        created = datetime.fromtimestamp(post.created_utc).strftime("%Y-%m-%d")

        # Truncate long titles so they fit the terminal width
        short_title = post.title[:55] + "…" if len(post.title) > 55 else post.title

        print(f"{post.score:<8} {post.num_comments:<10} {created:<12} {short_title}")

    print(f"\nSuccessfully fetched {len(posts)} posts.")

    # ── Show full details for the first post ──────────────────────────────────
    print("\n--- Full details for post #1 ---")
    top = posts[0]
    print(f"  title       : {top.title}")
    print(f"  score       : {top.score}")
    print(f"  upvote ratio: {top.upvote_ratio:.0%}")
    print(f"  comments    : {top.num_comments}")
    print(f"  url         : {top.url}")
    print(f"  created     : {datetime.fromtimestamp(top.created_utc)}")
    print(f"  author      : u/{top.author}")
    print(f"  subreddit   : r/{top.subreddit}")

except prawcore.exceptions.ResponseException as e:
    # This exception fires when the API returns a non-200 status.
    # Most common causes:
    #   401 Unauthorized — client_id or client_secret is wrong
    #   403 Forbidden    — user_agent is missing or malformed
    print(f"\nAPI error: {e}")
    print("\nTroubleshooting checklist:")
    print("  1. Did you replace YOUR_CLIENT_ID with the real value from reddit.com/prefs/apps?")
    print("  2. Did you replace YOUR_CLIENT_SECRET with the real secret?")
    print("  3. Did you choose 'script' (not 'web app') when creating the app?")
    print("  4. Is your Reddit account in good standing (not banned/suspended)?")

except prawcore.exceptions.OAuthException as e:
    print(f"\nOAuth error: {e}")
    print("Double-check your client_id and client_secret — one of them is incorrect.")

except Exception as e:
    print(f"\nUnexpected error: {type(e).__name__}: {e}")
