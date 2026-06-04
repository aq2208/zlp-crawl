"""
Lesson 10-01: Jira REST API Setup
===================================
Jira uses HTTP Basic Auth with your email address and an API token.
No special library is required — the standard `requests` library is enough.

SETUP STEPS (do this once — takes ~3 minutes)
----------------------------------------------
Step 1: Create an API token:
          - Go to https://id.atlassian.com/manage-profile/security/api-tokens
          - Click "Create API token"
          - Give it a label (e.g. "my-crawler")
          - Copy the token immediately — you will NOT be able to see it again

Step 2: Collect your three credentials:
          - JIRA_URL       : your Jira instance, e.g. "https://yourcompany.atlassian.net"
          - JIRA_EMAIL     : the email address on your Atlassian account
          - JIRA_API_TOKEN : the token you just copied

Step 3: Set them as environment variables (recommended):
          export JIRA_URL="https://yourcompany.atlassian.net"
          export JIRA_EMAIL="you@company.com"
          export JIRA_API_TOKEN="your_token_here"

        OR replace the placeholder strings directly in this file for testing.

Step 4: Run this file to verify the connection:
          python3 01_jira_setup.py

HOW AUTH WORKS
---------------
Jira uses HTTP Basic Authentication, but instead of a password, you supply
your API token. The credentials are combined as "email:token", then encoded
to Base64, and sent in the Authorization header on every request:

  Authorization: Basic <base64("email:token")>

Python's standard library handles the encoding — no external package needed.
"""

import base64
import requests
from config import JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN

# =============================================================================
# CREDENTIALS — fill in JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN in config.py
# =============================================================================

# =============================================================================
# BUILD THE AUTHORIZATION HEADER
# =============================================================================

# Combine email and token as "email:token", encode to bytes, then to Base64,
# then decode back to a UTF-8 string to embed in the header.
credentials_str = f"{JIRA_EMAIL}:{JIRA_API_TOKEN}"
credentials_b64 = base64.b64encode(credentials_str.encode("utf-8")).decode("utf-8")

headers = {
    "Authorization": f"Basic {credentials_b64}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

# =============================================================================
# TEST CONNECTION — GET /rest/api/3/myself
# =============================================================================
# This endpoint returns information about the authenticated user.
# It's the simplest way to verify that your credentials are correct.

url = f"{JIRA_URL}/rest/api/3/myself"

print(f"Testing connection to: {JIRA_URL}")
print(f"Authenticating as   : {JIRA_EMAIL}\n")

try:
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()   # raises HTTPError for 4xx / 5xx responses

    user = response.json()

    print("Connection successful!")
    print(f"  Display name  : {user.get('displayName', 'N/A')}")
    print(f"  Email         : {user.get('emailAddress', 'N/A')}")
    print(f"  Account ID    : {user.get('accountId', 'N/A')}")
    print(f"  Account type  : {user.get('accountType', 'N/A')}")
    print(f"  Time zone     : {user.get('timeZone', 'N/A')}")
    print(f"  Locale        : {user.get('locale', 'N/A')}")

    print("\nYour credentials are set up correctly. Proceed to 02_fetch_issues.py.")

except requests.exceptions.HTTPError as e:
    status = response.status_code
    print(f"HTTP error {status}: {e}")
    print()

    if status == 401:
        print("401 Unauthorized — credentials are wrong. Checklist:")
        print("  1. Is JIRA_EMAIL exactly the email on your Atlassian account?")
        print("  2. Is JIRA_API_TOKEN the token (not your password)?")
        print("     → Re-generate at: https://id.atlassian.com/manage-profile/security/api-tokens")
        print("  3. Did you copy the token completely (no trailing spaces)?")
    elif status == 403:
        print("403 Forbidden — you do not have permission to access this resource.")
        print("  Contact your Jira admin to confirm your account has API access.")
    elif status == 404:
        print("404 Not Found — the JIRA_URL may be wrong.")
        print(f"  Tried: {url}")
        print("  Expected format: https://yourcompany.atlassian.net")
    else:
        print(f"Response body: {response.text[:300]}")

except requests.exceptions.ConnectionError:
    print(f"Connection error — could not reach {JIRA_URL}")
    print("  Check that JIRA_URL is correct and you have internet access.")

except Exception as e:
    print(f"Unexpected error: {type(e).__name__}: {e}")
