"""
Lesson 10-02: Fetching Issues with JQL
========================================
JQL (Jira Query Language) is a SQL-like language for searching Jira issues.
We send a POST to /rest/api/3/search with a JQL string and get back a list
of issues with the fields we request.

Prerequisites: complete 01_jira_setup.py and confirm connection works.

Run:
    python3 02_fetch_issues.py

ABOUT JQL
----------
JQL lets you filter issues by project, type, status, assignee, date range,
sprint, label, and many more fields. A few examples:

  All open bugs in a project:
    project = PROJ AND issuetype = Bug AND status != Done

  Issues updated in the last 30 days:
    project = PROJ AND updated >= -30d

  Issues in the current sprint:
    sprint in openSprints() AND project = PROJ

  High-priority unresolved issues:
    project = PROJ AND priority in (Highest, High) AND resolution = Unresolved

  Issues assigned to me:
    project = PROJ AND assignee = currentUser()

JQL operators: =, !=, >, <, >=, <=, in (...), not in (...), is EMPTY, is not EMPTY
JQL functions: currentUser(), openSprints(), closedSprints(), startOfDay(), endOfWeek()
Date values  : -30d, -1w, "2024-01-01", startOfMonth()
"""

import os
import base64
import csv
import requests
from datetime import datetime, timezone

# =============================================================================
# CREDENTIALS
# =============================================================================

from config import JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN

credentials_b64 = base64.b64encode(
    f"{JIRA_EMAIL}:{JIRA_API_TOKEN}".encode("utf-8")
).decode("utf-8")

headers = {
    "Authorization": f"Basic {credentials_b64}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

# =============================================================================
# CONFIGURATION
# =============================================================================

# Replace PROJ with your actual Jira project key (e.g. "ENG", "BACKEND", "OPS")
PROJECT_KEY = "PROJ"

# Choose one of the JQL examples below or write your own
JQL_QUERY = f"project = {PROJECT_KEY} AND updated >= -30d ORDER BY updated DESC"

# Other JQL examples — uncomment to try:
# JQL_QUERY = f"project = {PROJECT_KEY} AND issuetype = Bug AND status != Done ORDER BY priority ASC"
# JQL_QUERY = f"sprint in openSprints() AND project = {PROJECT_KEY} ORDER BY status ASC"
# JQL_QUERY = f"project = {PROJECT_KEY} AND priority in (Highest, High) AND resolution = Unresolved"

MAX_RESULTS = 100    # Jira returns max 100 per request by default (up to 100)
OUTPUT_FILE = "reports/jira_issues.csv"

# Fields to retrieve for each issue.
# Requesting only the fields you need is more efficient.
FIELDS = [
    "summary",
    "status",
    "assignee",
    "priority",
    "issuetype",
    "created",
    "updated",
    "resolutiondate",
    "reporter",
    "labels",
]

# =============================================================================
# HELPER: parse ISO 8601 dates from Jira
# =============================================================================

def parse_jira_date(date_str):
    """Convert a Jira ISO 8601 timestamp to a YYYY-MM-DD string.

    Jira returns dates like "2024-06-01T10:30:00.000+0000".
    datetime.fromisoformat() in Python 3.7+ handles these formats.
    We strip the timezone offset to keep things simple.
    """
    if not date_str:
        return ""
    try:
        # Jira timestamps end in "+0000" or "+05:30"; strip after 'T' date part
        # For simplicity, just take the first 10 characters (YYYY-MM-DD)
        return date_str[:10]
    except Exception:
        return date_str

# =============================================================================
# FETCH ISSUES VIA /rest/api/3/search
# =============================================================================

search_url = f"{JIRA_URL}/rest/api/3/search"

# The search API uses POST with a JSON body.
# "fields" controls which data is returned per issue — keeps the response small.
payload = {
    "jql": JQL_QUERY,
    "maxResults": MAX_RESULTS,
    "startAt": 0,
    "fields": FIELDS,
}

print(f"Jira project  : {PROJECT_KEY}")
print(f"JQL query     : {JQL_QUERY}")
print(f"Max results   : {MAX_RESULTS}\n")

print("Fetching issues...")

try:
    response = requests.post(search_url, headers=headers, json=payload, timeout=15)
    response.raise_for_status()
    data = response.json()

except requests.exceptions.HTTPError as e:
    print(f"HTTP error: {e}")
    print(f"Response: {response.text[:500]}")
    raise SystemExit(1)

except requests.exceptions.ConnectionError:
    print(f"Could not connect to {JIRA_URL}. Check JIRA_URL and internet access.")
    raise SystemExit(1)

total_available = data.get("total", 0)
issues = data.get("issues", [])

print(f"Total matching issues in Jira : {total_available}")
print(f"Issues fetched this request   : {len(issues)}\n")

# =============================================================================
# EXTRACT FIELDS FROM EACH ISSUE
# =============================================================================

rows = []

for issue in issues:
    key = issue.get("key", "")
    fields = issue.get("fields", {})

    # Nested fields use .get() with a default dict/string to avoid KeyError
    summary = fields.get("summary", "")
    status = fields.get("status", {}).get("name", "")
    issue_type = fields.get("issuetype", {}).get("name", "")
    priority = fields.get("priority", {}).get("name", "")

    # Assignee and reporter can be None if unassigned
    assignee_obj = fields.get("assignee") or {}
    assignee = assignee_obj.get("displayName", "Unassigned")

    reporter_obj = fields.get("reporter") or {}
    reporter = reporter_obj.get("displayName", "")

    # Labels is a list of strings
    labels = ", ".join(fields.get("labels", []))

    created = parse_jira_date(fields.get("created", ""))
    updated = parse_jira_date(fields.get("updated", ""))
    resolutiondate = parse_jira_date(fields.get("resolutiondate", ""))

    rows.append({
        "key": key,
        "summary": summary,
        "status": status,
        "issue_type": issue_type,
        "priority": priority,
        "assignee": assignee,
        "reporter": reporter,
        "labels": labels,
        "created": created,
        "updated": updated,
        "resolutiondate": resolutiondate,
    })

# =============================================================================
# SAVE TO CSV
# =============================================================================

os.makedirs("reports", exist_ok=True)

fieldnames = [
    "key", "summary", "status", "issue_type", "priority",
    "assignee", "reporter", "labels", "created", "updated", "resolutiondate",
]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Saved {len(rows)} issues to {OUTPUT_FILE}")

# ── Quick preview ─────────────────────────────────────────────────────────────
print(f"\n{'Key':<12} {'Status':<15} {'Type':<12} {'Priority':<10} Summary")
print("-" * 90)
for row in rows[:10]:
    short = row["summary"][:45] + "…" if len(row["summary"]) > 45 else row["summary"]
    print(f"{row['key']:<12} {row['status']:<15} {row['issue_type']:<12} {row['priority']:<10} {short}")

if len(rows) > 10:
    print(f"  ... and {len(rows) - 10} more rows in {OUTPUT_FILE}")
