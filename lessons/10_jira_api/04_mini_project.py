"""
Lesson 10-04: Mini Project — Jira Sprint Health Report (HTML)
===============================================================
End-to-end template:
  1. Fetch the last 30 days of issues from Jira (or use sample data)
  2. Analyze with pandas
  3. Generate an HTML report with Jinja2 and save to reports/jira_report.html

Report sections:
  - Sprint Health Summary (headline numbers)
  - Status Breakdown (table + bar chart as ASCII in HTML)
  - Issues per Assignee
  - Bug Trend (created vs resolved per week)

Prerequisites:
  - pip3 install jinja2        (usually already installed)
  - Complete 01_jira_setup.py  (optional — sample data is built-in)

Run:
    python3 04_mini_project.py
    open reports/jira_report.html   (macOS)

SETUP REMINDER
--------------
  export JIRA_URL="https://yourcompany.atlassian.net"
  export JIRA_EMAIL="you@company.com"
  export JIRA_API_TOKEN="your_token_here"
"""

import os
import base64
import requests
import pandas as pd
from datetime import datetime
from jinja2 import Template

# =============================================================================
# CREDENTIALS
# =============================================================================

from config import JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN

PROJECT_KEY = "PROJ"
OUTPUT_HTML = "reports/jira_report.html"

# =============================================================================
# SAMPLE DATA — last 30 days of activity (20 issues)
# =============================================================================

SAMPLE_ISSUES = [
    {"key": "PROJ-101", "summary": "Login page crashes on mobile Safari",         "status": "Done",        "issue_type": "Bug",     "priority": "High",    "assignee": "Alice Chen",  "created": "2024-05-07", "resolutiondate": "2024-05-13"},
    {"key": "PROJ-102", "summary": "Add dark mode to settings panel",             "status": "In Progress", "issue_type": "Task",    "priority": "Medium",  "assignee": "Bob Kim",     "created": "2024-05-08", "resolutiondate": ""},
    {"key": "PROJ-103", "summary": "Export button not visible on small screens",  "status": "Done",        "issue_type": "Bug",     "priority": "Medium",  "assignee": "Alice Chen",  "created": "2024-05-10", "resolutiondate": "2024-05-16"},
    {"key": "PROJ-104", "summary": "Implement CSV download for reports",          "status": "Done",        "issue_type": "Feature", "priority": "High",    "assignee": "Carol Tan",   "created": "2024-05-11", "resolutiondate": "2024-05-20"},
    {"key": "PROJ-105", "summary": "Search results do not update on filter",      "status": "Blocked",     "issue_type": "Bug",     "priority": "High",    "assignee": "Bob Kim",     "created": "2024-05-12", "resolutiondate": ""},
    {"key": "PROJ-106", "summary": "Refactor authentication middleware",          "status": "In Progress", "issue_type": "Task",    "priority": "Medium",  "assignee": "David Lee",   "created": "2024-05-13", "resolutiondate": ""},
    {"key": "PROJ-107", "summary": "Notification emails not sent on task close",  "status": "Done",        "issue_type": "Bug",     "priority": "High",    "assignee": "Carol Tan",   "created": "2024-05-14", "resolutiondate": "2024-05-19"},
    {"key": "PROJ-108", "summary": "Add pagination to issues list API",           "status": "Open",        "issue_type": "Feature", "priority": "Low",     "assignee": "Alice Chen",  "created": "2024-05-15", "resolutiondate": ""},
    {"key": "PROJ-109", "summary": "Performance: slow query on dashboard load",   "status": "Done",        "issue_type": "Bug",     "priority": "Highest", "assignee": "David Lee",   "created": "2024-05-17", "resolutiondate": "2024-05-21"},
    {"key": "PROJ-110", "summary": "Write unit tests for payment module",         "status": "In Progress", "issue_type": "Task",    "priority": "Medium",  "assignee": "Bob Kim",     "created": "2024-05-18", "resolutiondate": ""},
    {"key": "PROJ-111", "summary": "Session expires too quickly (15 min)",        "status": "Done",        "issue_type": "Bug",     "priority": "Medium",  "assignee": "Carol Tan",   "created": "2024-05-20", "resolutiondate": "2024-05-27"},
    {"key": "PROJ-112", "summary": "Integrate Stripe webhook for subscriptions",  "status": "Open",        "issue_type": "Feature", "priority": "High",    "assignee": "David Lee",   "created": "2024-05-21", "resolutiondate": ""},
    {"key": "PROJ-113", "summary": "PDF export missing table borders",            "status": "Done",        "issue_type": "Bug",     "priority": "Low",     "assignee": "Alice Chen",  "created": "2024-05-22", "resolutiondate": "2024-05-28"},
    {"key": "PROJ-114", "summary": "Update onboarding email copy",               "status": "Done",        "issue_type": "Task",    "priority": "Low",     "assignee": "Bob Kim",     "created": "2024-05-23", "resolutiondate": "2024-05-25"},
    {"key": "PROJ-115", "summary": "Rate limiter not applied to /api/search",     "status": "Blocked",     "issue_type": "Bug",     "priority": "Highest", "assignee": "David Lee",   "created": "2024-05-25", "resolutiondate": ""},
    {"key": "PROJ-116", "summary": "Add bulk delete for completed tasks",         "status": "Open",        "issue_type": "Feature", "priority": "Medium",  "assignee": "Carol Tan",   "created": "2024-05-26", "resolutiondate": ""},
    {"key": "PROJ-117", "summary": "Broken avatar upload on profile page",        "status": "Done",        "issue_type": "Bug",     "priority": "Medium",  "assignee": "Alice Chen",  "created": "2024-05-27", "resolutiondate": "2024-06-01"},
    {"key": "PROJ-118", "summary": "Add keyboard shortcuts for power users",      "status": "Open",        "issue_type": "Feature", "priority": "Low",     "assignee": "Bob Kim",     "created": "2024-05-29", "resolutiondate": ""},
    {"key": "PROJ-119", "summary": "Signup form validation missing for phone",    "status": "In Progress", "issue_type": "Bug",     "priority": "Medium",  "assignee": "Carol Tan",   "created": "2024-05-30", "resolutiondate": ""},
    {"key": "PROJ-120", "summary": "Cache invalidation after user role change",   "status": "Open",        "issue_type": "Task",    "priority": "High",    "assignee": "David Lee",   "created": "2024-06-01", "resolutiondate": ""},
]

# =============================================================================
# STEP 1: FETCH DATA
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
        req_headers = {
            "Authorization": f"Basic {credentials_b64}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        jql = f"project = {PROJECT_KEY} AND created >= -30d ORDER BY created DESC"
        payload = {
            "jql": jql,
            "maxResults": 100,
            "startAt": 0,
            "fields": ["summary", "status", "issuetype", "priority", "assignee",
                       "created", "resolutiondate"],
        }

        print(f"Fetching last 30 days of issues for {PROJECT_KEY}...")
        resp = requests.post(
            f"{JIRA_URL}/rest/api/3/search",
            headers=req_headers,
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
# STEP 2: ANALYZE WITH PANDAS
# =============================================================================

df = pd.DataFrame(rows)
df["created"] = pd.to_datetime(df["created"], errors="coerce")
df["resolutiondate"] = pd.to_datetime(df["resolutiondate"], errors="coerce")

total_issues = len(df)
done_count = int((df["status"] == "Done").sum())
blocked_count = int((df["status"] == "Blocked").sum())
open_count = int(df["status"].isin(["Open", "In Progress"]).sum())

completion_rate = done_count / total_issues * 100 if total_issues > 0 else 0

# Resolution time
resolved = df.dropna(subset=["resolutiondate"]).copy()
resolved["resolution_days"] = (resolved["resolutiondate"] - resolved["created"]).dt.days
avg_resolution = resolved["resolution_days"].mean() if len(resolved) > 0 else 0

# Status breakdown
status_counts = df["status"].value_counts().reset_index()
status_counts.columns = ["status", "count"]
status_counts["pct"] = (status_counts["count"] / total_issues * 100).round(1)

# Issues per assignee
assignee_counts = df["assignee"].value_counts().reset_index()
assignee_counts.columns = ["assignee", "count"]

# Bug trend per week
df["created_week"] = df["created"].dt.to_period("W").astype(str)
bugs_df = df[df["issue_type"] == "Bug"].copy()

if len(resolved) > 0:
    resolved["resolved_week"] = resolved["resolutiondate"].dt.to_period("W").astype(str)
    bugs_resolved = resolved[resolved["issue_type"] == "Bug"]
    resolved_per_week = bugs_resolved.groupby("resolved_week").size().rename("resolved")
else:
    resolved_per_week = pd.Series(dtype=int, name="resolved")

created_per_week = bugs_df.groupby("created_week").size().rename("created")
bug_trend = pd.concat([created_per_week, resolved_per_week], axis=1).fillna(0).astype(int)
bug_trend = bug_trend.reset_index().rename(columns={"index": "week", "created_week": "week"})

# =============================================================================
# STEP 3: JINJA2 HTML TEMPLATE
# =============================================================================

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Jira Sprint Health Report — {{ project_key }}</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
           margin: 0; padding: 20px 40px; background: #f5f6fa; color: #2d3748; }
    h1   { color: #1a202c; border-bottom: 3px solid #4299e1; padding-bottom: 10px; }
    h2   { color: #2b6cb0; margin-top: 40px; }
    .summary-grid { display: flex; gap: 20px; flex-wrap: wrap; margin: 20px 0; }
    .card { background: white; border-radius: 10px; padding: 20px 28px;
            box-shadow: 0 2px 8px rgba(0,0,0,.08); min-width: 140px; text-align: center; }
    .card .number { font-size: 2.4em; font-weight: 700; color: #2b6cb0; }
    .card .label  { font-size: 0.85em; color: #718096; margin-top: 4px; }
    table { border-collapse: collapse; width: 100%; background: white;
            border-radius: 10px; overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,.08); margin-bottom: 30px; }
    th    { background: #2b6cb0; color: white; padding: 12px 16px; text-align: left; font-size: 0.9em; }
    td    { padding: 10px 16px; border-bottom: 1px solid #e2e8f0; font-size: 0.9em; }
    tr:last-child td { border-bottom: none; }
    tr:nth-child(even) td { background: #f7fafc; }
    .bar-bg   { background: #e2e8f0; border-radius: 4px; height: 14px; }
    .bar-fill { background: #4299e1; border-radius: 4px; height: 14px; }
    .badge    { display: inline-block; padding: 2px 10px; border-radius: 12px;
                font-size: 0.8em; font-weight: 600; }
    .badge-done     { background: #c6f6d5; color: #276749; }
    .badge-blocked  { background: #fed7d7; color: #9b2c2c; }
    .badge-progress { background: #bee3f8; color: #2c5282; }
    .badge-open     { background: #e9d8fd; color: #553c9a; }
    footer { margin-top: 50px; font-size: 0.8em; color: #a0aec0; text-align: center; }
  </style>
</head>
<body>

<h1>Jira Sprint Health Report — {{ project_key }}</h1>
<p style="color:#718096">Generated: {{ generated_at }} &nbsp;|&nbsp; Data: {{ data_source }}</p>

<!-- ── Section 1: Sprint Health Summary ─────────────────────────────────── -->
<h2>Sprint Health Summary</h2>
<div class="summary-grid">
  <div class="card"><div class="number">{{ total }}</div><div class="label">Total Issues</div></div>
  <div class="card"><div class="number" style="color:#276749">{{ done }}</div><div class="label">Done</div></div>
  <div class="card"><div class="number" style="color:#2c5282">{{ in_progress }}</div><div class="label">In Progress / Open</div></div>
  <div class="card"><div class="number" style="color:#9b2c2c">{{ blocked }}</div><div class="label">Blocked</div></div>
  <div class="card"><div class="number">{{ completion_rate }}%</div><div class="label">Completion Rate</div></div>
  <div class="card"><div class="number">{{ avg_resolution_days }}d</div><div class="label">Avg Resolution Time</div></div>
</div>

<!-- ── Section 2: Status Breakdown ──────────────────────────────────────── -->
<h2>Status Breakdown</h2>
<table>
  <thead><tr><th>Status</th><th>Count</th><th>%</th><th style="width:200px">Bar</th></tr></thead>
  <tbody>
  {% for row in status_rows %}
  <tr>
    <td>
      {% if row.status == "Done" %}<span class="badge badge-done">{{ row.status }}</span>
      {% elif row.status == "Blocked" %}<span class="badge badge-blocked">{{ row.status }}</span>
      {% elif row.status == "In Progress" %}<span class="badge badge-progress">{{ row.status }}</span>
      {% else %}<span class="badge badge-open">{{ row.status }}</span>{% endif %}
    </td>
    <td>{{ row.count }}</td>
    <td>{{ row.pct }}%</td>
    <td><div class="bar-bg"><div class="bar-fill" style="width:{{ row.pct }}%"></div></div></td>
  </tr>
  {% endfor %}
  </tbody>
</table>

<!-- ── Section 3: Issues per Assignee ───────────────────────────────────── -->
<h2>Issues per Assignee</h2>
<table>
  <thead><tr><th>Assignee</th><th>Issues</th><th style="width:200px">Bar</th></tr></thead>
  <tbody>
  {% for row in assignee_rows %}
  <tr>
    <td>{{ row.assignee }}</td>
    <td>{{ row.count }}</td>
    <td><div class="bar-bg"><div class="bar-fill" style="width:{{ (row.count / max_assignee_count * 100) | round(1) }}%"></div></div></td>
  </tr>
  {% endfor %}
  </tbody>
</table>

<!-- ── Section 4: Bug Trend ─────────────────────────────────────────────── -->
<h2>Bug Trend (Created vs Resolved per Week)</h2>
<table>
  <thead><tr><th>Week</th><th>Bugs Created</th><th>Bugs Resolved</th></tr></thead>
  <tbody>
  {% for row in trend_rows %}
  <tr>
    <td>{{ row.week }}</td>
    <td>{{ row.created }}</td>
    <td>{{ row.resolved }}</td>
  </tr>
  {% endfor %}
  </tbody>
</table>

<footer>
  Generated by zlp-crawl lessons/10_jira_api/04_mini_project.py &nbsp;|&nbsp;
  Data: {{ data_source }}
</footer>
</body>
</html>
"""

# =============================================================================
# STEP 4: RENDER AND SAVE
# =============================================================================

template = Template(HTML_TEMPLATE)

max_assignee_count = int(assignee_counts["count"].max()) if len(assignee_counts) > 0 else 1

html_output = template.render(
    project_key=PROJECT_KEY,
    generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    data_source="sample data" if use_sample else "Jira API",
    total=total_issues,
    done=done_count,
    blocked=blocked_count,
    in_progress=open_count,
    completion_rate=round(completion_rate, 1),
    avg_resolution_days=round(avg_resolution, 1),
    status_rows=status_counts.to_dict("records"),
    assignee_rows=assignee_counts.to_dict("records"),
    max_assignee_count=max_assignee_count,
    trend_rows=bug_trend.to_dict("records"),
)

os.makedirs("reports", exist_ok=True)

with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_output)

print(f"Report saved to {OUTPUT_HTML}")
print(f"\nSummary:")
print(f"  Total issues     : {total_issues}")
print(f"  Completion rate  : {completion_rate:.1f}%")
print(f"  Blocked issues   : {blocked_count}")
print(f"  Avg resolution   : {avg_resolution:.1f} days")
print(f"\nOpen the report:")
print(f"  open {OUTPUT_HTML}   (macOS)")
print(f"  start {OUTPUT_HTML}  (Windows)")
