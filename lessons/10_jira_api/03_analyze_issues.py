"""
Lesson 10-03: Analyzing Jira Sprint Issues with Pandas
========================================================
Fetch the current sprint's issues, save to CSV, then analyze with pandas:
  - Status distribution
  - Average resolution time
  - Issues per assignee
  - Bug vs Feature/Task ratio
  - Issues created vs resolved per week (trend)

Run:
    python3 03_analyze_issues.py

If credentials are not set up, the script falls back to sample data so you
can run and understand the full analysis section without a Jira account.
"""

import os
import base64
import csv
import pandas as pd
import requests

# =============================================================================
# CREDENTIALS
# =============================================================================

from config import JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN

PROJECT_KEY = "PROJ"
OUTPUT_FILE = "reports/jira_sprint_issues.csv"

# =============================================================================
# SAMPLE DATA — 20 rows so the analysis always works without credentials
# =============================================================================

SAMPLE_ISSUES = [
    {"key": "PROJ-101", "summary": "Login page crashes on mobile Safari",       "status": "Done",        "issue_type": "Bug",  "priority": "High",    "assignee": "Alice Chen",   "created": "2024-05-27", "resolutiondate": "2024-06-03"},
    {"key": "PROJ-102", "summary": "Add dark mode to settings panel",            "status": "In Progress", "issue_type": "Task", "priority": "Medium",  "assignee": "Bob Kim",      "created": "2024-05-28", "resolutiondate": ""},
    {"key": "PROJ-103", "summary": "Export button not visible on small screens", "status": "Done",        "issue_type": "Bug",  "priority": "Medium",  "assignee": "Alice Chen",   "created": "2024-05-28", "resolutiondate": "2024-06-04"},
    {"key": "PROJ-104", "summary": "Implement CSV download for reports",         "status": "Done",        "issue_type": "Feature","priority": "High",  "assignee": "Carol Tan",   "created": "2024-05-29", "resolutiondate": "2024-06-05"},
    {"key": "PROJ-105", "summary": "Search results do not update on filter change","status": "Blocked",   "issue_type": "Bug",  "priority": "High",    "assignee": "Bob Kim",      "created": "2024-05-29", "resolutiondate": ""},
    {"key": "PROJ-106", "summary": "Refactor authentication middleware",          "status": "In Progress", "issue_type": "Task", "priority": "Medium",  "assignee": "David Lee",    "created": "2024-05-30", "resolutiondate": ""},
    {"key": "PROJ-107", "summary": "Notification emails not sent on task close", "status": "Done",        "issue_type": "Bug",  "priority": "High",    "assignee": "Carol Tan",   "created": "2024-05-30", "resolutiondate": "2024-06-06"},
    {"key": "PROJ-108", "summary": "Add pagination to issues list API",          "status": "Open",        "issue_type": "Feature","priority": "Low",   "assignee": "Alice Chen",   "created": "2024-05-31", "resolutiondate": ""},
    {"key": "PROJ-109", "summary": "Performance: slow query on dashboard load",  "status": "Done",        "issue_type": "Bug",  "priority": "Highest", "assignee": "David Lee",    "created": "2024-05-31", "resolutiondate": "2024-06-02"},
    {"key": "PROJ-110", "summary": "Write unit tests for payment module",        "status": "In Progress", "issue_type": "Task", "priority": "Medium",  "assignee": "Bob Kim",      "created": "2024-06-01", "resolutiondate": ""},
    {"key": "PROJ-111", "summary": "Session expires too quickly (15 min)",       "status": "Done",        "issue_type": "Bug",  "priority": "Medium",  "assignee": "Carol Tan",   "created": "2024-06-01", "resolutiondate": "2024-06-05"},
    {"key": "PROJ-112", "summary": "Integrate Stripe webhook for subscriptions", "status": "Open",        "issue_type": "Feature","priority": "High",  "assignee": "David Lee",    "created": "2024-06-01", "resolutiondate": ""},
    {"key": "PROJ-113", "summary": "PDF export missing table borders",           "status": "Done",        "issue_type": "Bug",  "priority": "Low",     "assignee": "Alice Chen",   "created": "2024-06-02", "resolutiondate": "2024-06-06"},
    {"key": "PROJ-114", "summary": "Update onboarding email copy",               "status": "Done",        "issue_type": "Task", "priority": "Low",     "assignee": "Bob Kim",      "created": "2024-06-02", "resolutiondate": "2024-06-04"},
    {"key": "PROJ-115", "summary": "Rate limiter not applied to /api/search",    "status": "Blocked",     "issue_type": "Bug",  "priority": "Highest", "assignee": "David Lee",    "created": "2024-06-03", "resolutiondate": ""},
    {"key": "PROJ-116", "summary": "Add bulk delete for completed tasks",        "status": "Open",        "issue_type": "Feature","priority": "Medium","assignee": "Carol Tan",   "created": "2024-06-03", "resolutiondate": ""},
    {"key": "PROJ-117", "summary": "Broken avatar upload on profile page",       "status": "Done",        "issue_type": "Bug",  "priority": "Medium",  "assignee": "Alice Chen",   "created": "2024-06-03", "resolutiondate": "2024-06-07"},
    {"key": "PROJ-118", "summary": "Add keyboard shortcuts for power users",     "status": "Open",        "issue_type": "Feature","priority": "Low",   "assignee": "Bob Kim",      "created": "2024-06-04", "resolutiondate": ""},
    {"key": "PROJ-119", "summary": "Signup form validation missing for phone",   "status": "In Progress", "issue_type": "Bug",  "priority": "Medium",  "assignee": "Carol Tan",   "created": "2024-06-04", "resolutiondate": ""},
    {"key": "PROJ-120", "summary": "Cache invalidation after user role change",  "status": "Open",        "issue_type": "Task", "priority": "High",    "assignee": "David Lee",    "created": "2024-06-05", "resolutiondate": ""},
]

# =============================================================================
# STEP 1: FETCH DATA (or fall back to sample)
# =============================================================================

use_sample = False

if JIRA_API_TOKEN.startswith("YOUR_"):
    print("Credentials not configured — using sample data.\n")
    rows = SAMPLE_ISSUES
    use_sample = True
else:
    try:
        credentials_b64 = base64.b64encode(
            f"{JIRA_EMAIL}:{JIRA_API_TOKEN}".encode("utf-8")
        ).decode("utf-8")
        headers = {
            "Authorization": f"Basic {credentials_b64}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        jql = f"sprint in openSprints() AND project = {PROJECT_KEY} ORDER BY status ASC"
        payload = {
            "jql": jql,
            "maxResults": 100,
            "startAt": 0,
            "fields": ["summary", "status", "issuetype", "priority", "assignee",
                       "created", "resolutiondate"],
        }

        print(f"Fetching sprint issues for project {PROJECT_KEY}...")
        resp = requests.post(
            f"{JIRA_URL}/rest/api/3/search",
            headers=headers,
            json=payload,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        rows = []
        for issue in data.get("issues", []):
            f = issue.get("fields", {})
            rows.append({
                "key": issue.get("key", ""),
                "summary": f.get("summary", ""),
                "status": f.get("status", {}).get("name", ""),
                "issue_type": f.get("issuetype", {}).get("name", ""),
                "priority": f.get("priority", {}).get("name", ""),
                "assignee": (f.get("assignee") or {}).get("displayName", "Unassigned"),
                "created": (f.get("created") or "")[:10],
                "resolutiondate": (f.get("resolutiondate") or "")[:10],
            })

        print(f"Fetched {len(rows)} issues.\n")

    except Exception as e:
        print(f"API error: {e}\nFalling back to sample data.\n")
        rows = SAMPLE_ISSUES
        use_sample = True

# =============================================================================
# STEP 2: SAVE AND LOAD WITH PANDAS
# =============================================================================

os.makedirs("reports", exist_ok=True)

fieldnames = ["key", "summary", "status", "issue_type", "priority",
              "assignee", "created", "resolutiondate"]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

df = pd.read_csv(OUTPUT_FILE)
df["created"] = pd.to_datetime(df["created"], errors="coerce")
df["resolutiondate"] = pd.to_datetime(df["resolutiondate"], errors="coerce")

# =============================================================================
# STEP 3: ANALYSIS
# =============================================================================

print("=" * 60)
print("JIRA SPRINT ANALYSIS")
print(f"Project     : {PROJECT_KEY}")
print(f"Issues      : {len(df)}")
print(f"Data source : {'sample data' if use_sample else 'live Jira API'}")
print("=" * 60)

# ── 1. Status distribution ────────────────────────────────────────────────────
status_counts = df["status"].value_counts()

print("\n--- STATUS DISTRIBUTION ---")
for status, count in status_counts.items():
    pct = count / len(df) * 100
    bar = "#" * count
    print(f"  {status:<15} : {count:>3} ({pct:>5.1f}%)  {bar}")

# ── 2. Average resolution time ────────────────────────────────────────────────
# Only issues that have both a created and a resolutiondate are resolved
resolved = df.dropna(subset=["resolutiondate"]).copy()
resolved["resolution_days"] = (resolved["resolutiondate"] - resolved["created"]).dt.days

print(f"\n--- RESOLUTION TIME (resolved issues: {len(resolved)}) ---")
if len(resolved) > 0:
    print(f"  Average : {resolved['resolution_days'].mean():.1f} days")
    print(f"  Median  : {resolved['resolution_days'].median():.1f} days")
    print(f"  Fastest : {resolved['resolution_days'].min()} days")
    print(f"  Slowest : {resolved['resolution_days'].max()} days")
else:
    print("  No resolved issues in this dataset.")

# ── 3. Issues per assignee ────────────────────────────────────────────────────
print("\n--- ISSUES PER ASSIGNEE ---")
assignee_counts = df["assignee"].value_counts()
for assignee, count in assignee_counts.items():
    bar = "#" * count
    print(f"  {assignee:<20} : {count:>3}  {bar}")

# ── 4. Bug vs Feature/Task ratio ─────────────────────────────────────────────
print("\n--- ISSUE TYPE BREAKDOWN ---")
type_counts = df["issue_type"].value_counts()
total = len(df)
for issue_type, count in type_counts.items():
    pct = count / total * 100
    print(f"  {issue_type:<12} : {count:>3} ({pct:>5.1f}%)")

bug_count = type_counts.get("Bug", 0)
non_bug_count = total - bug_count
ratio = bug_count / non_bug_count if non_bug_count > 0 else 0
print(f"\n  Bug : Non-Bug ratio = {ratio:.2f}  ({bug_count} bugs / {non_bug_count} non-bugs)")

if ratio > 0.5:
    print("  Note: High bug ratio — sprint may be mostly firefighting.")
else:
    print("  Note: Healthy ratio — mostly feature/task work.")

# ── 5. Issues created vs resolved per week (trend) ───────────────────────────
print("\n--- WEEKLY TREND: Created vs Resolved ---")

# Group by ISO calendar week
df["created_week"] = df["created"].dt.to_period("W")
resolved["resolved_week"] = resolved["resolutiondate"].dt.to_period("W")

created_per_week = df.groupby("created_week").size().rename("created")
resolved_per_week = resolved.groupby("resolved_week").size().rename("resolved")

# Align the two series on a shared index
trend = pd.concat([created_per_week, resolved_per_week], axis=1).fillna(0).astype(int)
trend = trend.sort_index()

print(f"  {'Week':<20} {'Created':>8} {'Resolved':>9}")
print("  " + "-" * 40)
for week, row in trend.iterrows():
    print(f"  {str(week):<20} {row['created']:>8} {row['resolved']:>9}")

print("\nDone.")
