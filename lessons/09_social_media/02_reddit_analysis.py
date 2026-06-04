"""
Lesson 09-02: Reddit Data Analysis
====================================
Fetch 100 hot posts from a subreddit, save to CSV, then analyze with pandas.

Prerequisites: complete 01_reddit_setup.py and confirm credentials work.

Run:
    python3 02_reddit_analysis.py

If credentials are not set up yet, the script falls back to sample data
so you can still run the full analysis section.
"""

import os
import csv
import pandas as pd
from datetime import datetime

# ── Try importing PRAW; fall back gracefully if not installed ─────────────────
try:
    import praw
    import prawcore.exceptions
    PRAW_AVAILABLE = True
except ImportError:
    PRAW_AVAILABLE = False
    print("praw not installed (pip3 install praw). Running with sample data.\n")

# =============================================================================
# CONFIGURATION
# =============================================================================

from config import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT

SUBREDDIT_NAME = "technology"   # change to any subreddit you like
POST_LIMIT = 100
OUTPUT_FILE = "reports/reddit_posts.csv"

# =============================================================================
# SAMPLE DATA — used when credentials are missing or PRAW is not installed
# This lets the analysis section always run, even without API access.
# =============================================================================

SAMPLE_ROWS = [
    {"title": "AI models can now write better code than most developers", "score": 4521, "url": "https://example.com/1", "num_comments": 312, "created_date": "2024-06-01", "subreddit": "technology"},
    {"title": "Major cloud outage affects millions of users worldwide", "score": 3892, "url": "https://example.com/2", "num_comments": 478, "created_date": "2024-06-01", "subreddit": "technology"},
    {"title": "New open-source LLM beats GPT-4 on coding benchmarks", "score": 5210, "url": "https://example.com/3", "num_comments": 891, "created_date": "2024-06-02", "subreddit": "technology"},
    {"title": "Privacy regulators fine tech giant $1.2 billion", "score": 7643, "url": "https://example.com/4", "num_comments": 1023, "created_date": "2024-06-02", "subreddit": "technology"},
    {"title": "Researchers demonstrate room-temperature superconductor", "score": 9821, "url": "https://example.com/5", "num_comments": 2341, "created_date": "2024-06-03", "subreddit": "technology"},
    {"title": "Tech layoffs continue: 3,000 jobs cut this week", "score": 6102, "url": "https://example.com/6", "num_comments": 954, "created_date": "2024-06-03", "subreddit": "technology"},
    {"title": "EU passes landmark AI liability law", "score": 4887, "url": "https://example.com/7", "num_comments": 673, "created_date": "2024-06-03", "subreddit": "technology"},
    {"title": "Open-source alternative to Photoshop hits v2.0", "score": 3321, "url": "https://example.com/8", "num_comments": 412, "created_date": "2024-06-04", "subreddit": "technology"},
    {"title": "Satellite internet now available in 100+ countries", "score": 2987, "url": "https://example.com/9", "num_comments": 287, "created_date": "2024-06-04", "subreddit": "technology"},
    {"title": "Developer builds fully functional PC inside a keyboard", "score": 8954, "url": "https://example.com/10", "num_comments": 1678, "created_date": "2024-06-04", "subreddit": "technology"},
    {"title": "Python overtakes JavaScript as most-used language", "score": 5567, "url": "https://example.com/11", "num_comments": 784, "created_date": "2024-06-05", "subreddit": "technology"},
    {"title": "Self-driving taxis launch in three more US cities", "score": 4109, "url": "https://example.com/12", "num_comments": 543, "created_date": "2024-06-05", "subreddit": "technology"},
    {"title": "Memory leak bug in Linux kernel fixed after 12 years", "score": 3765, "url": "https://example.com/13", "num_comments": 421, "created_date": "2024-06-05", "subreddit": "technology"},
    {"title": "New battery technology charges EVs in 5 minutes", "score": 11234, "url": "https://example.com/14", "num_comments": 3012, "created_date": "2024-06-06", "subreddit": "technology"},
    {"title": "Quantum computer solves problem in seconds vs 10,000 years", "score": 9876, "url": "https://example.com/15", "num_comments": 2198, "created_date": "2024-06-06", "subreddit": "technology"},
    {"title": "Researchers find microplastics in human brain tissue", "score": 15432, "url": "https://example.com/16", "num_comments": 4521, "created_date": "2024-06-06", "subreddit": "technology"},
    {"title": "GitHub Copilot now suggests entire functions automatically", "score": 2341, "url": "https://example.com/17", "num_comments": 312, "created_date": "2024-06-07", "subreddit": "technology"},
    {"title": "Startup creates AI that can detect diseases from a photo", "score": 6789, "url": "https://example.com/18", "num_comments": 876, "created_date": "2024-06-07", "subreddit": "technology"},
    {"title": "Microsoft announces end of support for Windows 10", "score": 8123, "url": "https://example.com/19", "num_comments": 1543, "created_date": "2024-06-07", "subreddit": "technology"},
    {"title": "Fusion reactor breaks energy output record again", "score": 12987, "url": "https://example.com/20", "num_comments": 3456, "created_date": "2024-06-07", "subreddit": "technology"},
]

# =============================================================================
# STEP 1: FETCH DATA (or fall back to sample data)
# =============================================================================

use_sample = False

if not PRAW_AVAILABLE or REDDIT_CLIENT_ID.startswith("YOUR_"):
    print("Using sample data (credentials not configured).\n")
    rows = SAMPLE_ROWS
    use_sample = True
else:
    try:
        reddit = praw.Reddit(
            client_id=REDDIT_CLIENT_ID,
            client_secret=REDDIT_CLIENT_SECRET,
            user_agent=REDDIT_USER_AGENT,
        )

        print(f"Fetching {POST_LIMIT} hot posts from r/{SUBREDDIT_NAME}...")
        subreddit = reddit.subreddit(SUBREDDIT_NAME)

        rows = []
        for post in subreddit.hot(limit=POST_LIMIT):
            rows.append({
                "title": post.title,
                "score": post.score,
                "url": post.url,
                "num_comments": post.num_comments,
                "created_date": datetime.fromtimestamp(post.created_utc).strftime("%Y-%m-%d"),
                "subreddit": SUBREDDIT_NAME,
            })

        print(f"Fetched {len(rows)} posts.\n")

    except Exception as e:
        print(f"API error: {e}")
        print("Falling back to sample data.\n")
        rows = SAMPLE_ROWS
        use_sample = True

# =============================================================================
# STEP 2: SAVE TO CSV
# =============================================================================

os.makedirs("reports", exist_ok=True)

fieldnames = ["title", "score", "url", "num_comments", "created_date", "subreddit"]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Saved {len(rows)} rows to {OUTPUT_FILE}\n")

# =============================================================================
# STEP 3: LOAD WITH PANDAS AND ANALYZE
# =============================================================================

df = pd.read_csv(OUTPUT_FILE)

# Parse created_date as a proper datetime so we can use .dt accessor
df["created_date"] = pd.to_datetime(df["created_date"])

# Derive day-of-week name from the date
df["day_of_week"] = df["created_date"].dt.day_name()

print("=" * 60)
print("REDDIT ANALYSIS SUMMARY")
print(f"Subreddit : r/{df['subreddit'].iloc[0]}")
print(f"Posts     : {len(df)}")
print(f"Data source: {'sample data' if use_sample else 'live Reddit API'}")
print("=" * 60)

# ── Top 5 posts by score ──────────────────────────────────────────────────────
print("\n--- TOP 5 POSTS BY SCORE ---")
top5 = df.nlargest(5, "score")[["score", "num_comments", "title"]].reset_index(drop=True)
for _, row in top5.iterrows():
    short = row["title"][:60] + "…" if len(row["title"]) > 60 else row["title"]
    print(f"  score={row['score']:<6}  comments={row['num_comments']:<5}  {short}")

# ── Average score and comments ────────────────────────────────────────────────
avg_score = df["score"].mean()
avg_comments = df["num_comments"].mean()
median_score = df["score"].median()

print(f"\n--- AVERAGES ---")
print(f"  Average score    : {avg_score:.1f}")
print(f"  Median score     : {median_score:.1f}")
print(f"  Average comments : {avg_comments:.1f}")

# ── Posts by day of week ──────────────────────────────────────────────────────
# Day order for a clean display
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
posts_by_day = (
    df.groupby("day_of_week")
    .size()
    .reindex(DAY_ORDER)
    .dropna()
    .astype(int)
)

print(f"\n--- POSTS BY DAY OF WEEK ---")
for day, count in posts_by_day.items():
    bar = "#" * count
    print(f"  {day:<10} : {count:>3}  {bar}")

# ── Score vs. comments correlation ───────────────────────────────────────────
# df[["score", "num_comments"]].corr() returns a 2x2 correlation matrix.
# We pull the off-diagonal value (score vs. num_comments).
corr_matrix = df[["score", "num_comments"]].corr()
corr_value = corr_matrix.loc["score", "num_comments"]

print(f"\n--- SCORE vs. COMMENTS CORRELATION ---")
print(f"  Pearson r = {corr_value:.3f}")
if corr_value > 0.6:
    print("  Interpretation: strong positive correlation — popular posts get more comments")
elif corr_value > 0.3:
    print("  Interpretation: moderate positive correlation")
elif corr_value > 0:
    print("  Interpretation: weak positive correlation")
else:
    print("  Interpretation: weak or negative correlation — score and comments don't track closely")

print("\nDone.")
