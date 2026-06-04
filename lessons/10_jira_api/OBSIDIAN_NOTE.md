---
vault_path: "Data Engineering/06 - APIs/Jira REST API.md"
tags: [api, jira, atlassian, jql, rest, python, pandas]
---

# Jira REST API

## Authentication

Jira Cloud uses **HTTP Basic Auth** with your email address and an API token
(not your account password). The credentials are combined and Base64-encoded.

### Create an API Token

1. Go to <https://id.atlassian.com/manage-profile/security/api-tokens>
2. Click **Create API token**
3. Give it a name and copy the token immediately (shown only once)

### Build the Auth Header

```python
import base64, os

JIRA_URL       = os.environ.get("JIRA_URL",        "https://yourcompany.atlassian.net")
JIRA_EMAIL     = os.environ.get("JIRA_EMAIL",       "you@company.com")
JIRA_API_TOKEN = os.environ.get("JIRA_API_TOKEN",   "YOUR_API_TOKEN")

credentials_b64 = base64.b64encode(
    f"{JIRA_EMAIL}:{JIRA_API_TOKEN}".encode("utf-8")
).decode("utf-8")

headers = {
    "Authorization": f"Basic {credentials_b64}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}
```

### Test the Connection

```python
import requests

resp = requests.get(f"{JIRA_URL}/rest/api/3/myself", headers=headers, timeout=10)
resp.raise_for_status()
print(resp.json()["displayName"])   # your display name
```

---

## JQL — Jira Query Language

JQL is a SQL-like syntax for searching issues. You use it in the `jql` field of
the `/rest/api/3/search` payload.

### Common Filters

| Goal                            | JQL                                                               |
|---------------------------------|-------------------------------------------------------------------|
| All open bugs                   | `project = PROJ AND issuetype = Bug AND status != Done`          |
| Updated last 30 days            | `project = PROJ AND updated >= -30d`                             |
| Current sprint                  | `sprint in openSprints() AND project = PROJ`                     |
| High-priority unresolved        | `project = PROJ AND priority in (Highest, High) AND resolution = Unresolved` |
| Assigned to me                  | `project = PROJ AND assignee = currentUser()`                    |
| Created this week               | `project = PROJ AND created >= startOfWeek()`                    |

### JQL Operators

| Operator         | Meaning                          |
|------------------|----------------------------------|
| `=`, `!=`        | equals, not equals               |
| `>`, `<`, `>=`, `<=` | comparison (dates, numbers)  |
| `in (...)`       | value is in a list               |
| `not in (...)`   | value not in a list              |
| `is EMPTY`       | field has no value               |
| `is not EMPTY`   | field has a value                |
| `~`              | contains (text search)           |
| `AND`, `OR`, `NOT` | logical operators              |
| `ORDER BY field ASC/DESC` | sort results               |

### JQL Functions

```
currentUser()           — currently authenticated user
openSprints()           — IDs of all active sprints
closedSprints()         — completed sprints
startOfDay()            — midnight today
startOfWeek()           — Monday of the current week
startOfMonth()          — 1st of the current month
membersOf("group")      — users in a Jira group
```

---

## Key API Endpoints

| Method | Endpoint                        | Description                        |
|--------|---------------------------------|------------------------------------|
| GET    | `/rest/api/3/myself`            | Verify auth, get own user info     |
| POST   | `/rest/api/3/search`            | Search issues with JQL             |
| GET    | `/rest/api/3/issue/{key}`       | Get a single issue by key          |
| GET    | `/rest/api/3/project`           | List all accessible projects       |
| GET    | `/rest/api/3/project/{key}`     | Get a single project               |
| GET    | `/rest/api/3/board`             | List Scrum/Kanban boards (Agile)   |
| GET    | `/rest/agile/1.0/sprint/{id}/issue` | Issues in a specific sprint    |

---

## Fetching Issues (POST /rest/api/3/search)

```python
payload = {
    "jql": "project = PROJ AND updated >= -30d ORDER BY updated DESC",
    "maxResults": 100,      # max allowed per request
    "startAt": 0,           # for pagination (0, 100, 200, ...)
    "fields": [             # only request fields you need
        "summary", "status", "assignee", "priority",
        "issuetype", "created", "updated", "resolutiondate",
    ],
}

resp = requests.post(
    f"{JIRA_URL}/rest/api/3/search",
    headers=headers,
    json=payload,
    timeout=15,
)
resp.raise_for_status()
data = resp.json()

total = data["total"]           # total matching issues (may exceed maxResults)
issues = data["issues"]         # list of issue objects
```

### Pagination (when total > 100)

```python
all_issues = []
start = 0
page_size = 100

while True:
    payload["startAt"] = start
    resp = requests.post(f"{JIRA_URL}/rest/api/3/search", headers=headers, json=payload, timeout=15)
    data = resp.json()
    batch = data.get("issues", [])
    all_issues.extend(batch)
    start += len(batch)
    if start >= data["total"] or not batch:
        break
```

---

## Field Extraction Patterns

```python
for issue in issues:
    key    = issue["key"]                                    # e.g. "PROJ-42"
    fields = issue["fields"]

    summary        = fields.get("summary", "")
    status         = fields.get("status", {}).get("name", "")
    issue_type     = fields.get("issuetype", {}).get("name", "")
    priority       = fields.get("priority", {}).get("name", "")
    assignee       = (fields.get("assignee") or {}).get("displayName", "Unassigned")
    reporter       = (fields.get("reporter") or {}).get("displayName", "")
    labels         = ", ".join(fields.get("labels", []))

    # Dates: Jira returns ISO 8601, e.g. "2024-06-01T10:30:00.000+0000"
    created         = (fields.get("created") or "")[:10]      # "2024-06-01"
    updated         = (fields.get("updated") or "")[:10]
    resolutiondate  = (fields.get("resolutiondate") or "")[:10]  # "" if unresolved
```

---

## Analysis Patterns with Pandas

```python
import pandas as pd

df = pd.DataFrame(rows)
df["created"]        = pd.to_datetime(df["created"], errors="coerce")
df["resolutiondate"] = pd.to_datetime(df["resolutiondate"], errors="coerce")

# Status distribution
df["status"].value_counts()

# Resolution time in days
resolved = df.dropna(subset=["resolutiondate"])
resolved["resolution_days"] = (resolved["resolutiondate"] - resolved["created"]).dt.days
resolved["resolution_days"].mean()

# Issues per assignee
df["assignee"].value_counts()

# Bug vs Feature ratio
df["issue_type"].value_counts(normalize=True)

# Weekly trend
df["week"] = df["created"].dt.to_period("W")
df.groupby("week").size()
```

---

## Related Files

- `lessons/10_jira_api/01_jira_setup.py`    — auth setup + connection test
- `lessons/10_jira_api/02_fetch_issues.py`  — JQL search → CSV
- `lessons/10_jira_api/03_analyze_issues.py` — pandas analysis + fallback sample data
- `lessons/10_jira_api/04_mini_project.py`  — end-to-end: fetch → analyze → HTML report
