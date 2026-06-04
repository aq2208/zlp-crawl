"""
Lesson 11-01: Introduction to the Claude API
=============================================
Claude is Anthropic's AI assistant. Via the API, we can send it text
(called a "prompt") and receive a generated response — useful for
summarization, extraction, analysis, and more.

SETUP (one-time):
  pip3 install anthropic

  Then set your API key as an environment variable:
    macOS/Linux:  export ANTHROPIC_API_KEY=your-key-here
    Windows CMD:  set ANTHROPIC_API_KEY=your-key-here

  Or in Python (less secure — don't commit this to git!):
    client = anthropic.Anthropic(api_key="sk-ant-...")

WHY use an environment variable instead of hardcoding?
  - If you commit your key to GitHub, bots scan and steal it in minutes.
  - env vars are set per-session and never touch the source file.
"""

import sys
from config import ANTHROPIC_API_KEY

# ── 1. Import & setup ─────────────────────────────────────────────────────────
try:
    import anthropic
except ImportError:
    print("ERROR: anthropic library not installed.")
    print("Run:  pip3 install anthropic")
    sys.exit(1)

# os.environ.get() returns None if the variable doesn't exist.
# We default to "" so the Anthropic() constructor won't crash immediately —
# we handle the missing-key case ourselves below.
API_KEY = ANTHROPIC_API_KEY

if not API_KEY or API_KEY.startswith("YOUR_"):
    print("=" * 60)
    print("  Claude API key not found.")
    print("=" * 60)
    print()
    print("To use the Claude API, follow these steps:")
    print()
    print("  1. Sign up at: https://console.anthropic.com/")
    print("  2. Create an API key in your account settings.")
    print("  3. Set the environment variable before running this script:")
    print()
    print("     macOS / Linux:")
    print("       export ANTHROPIC_API_KEY=sk-ant-your-key-here")
    print("       python3 01_claude_api_intro.py")
    print()
    print("     Windows (Command Prompt):")
    print("       set ANTHROPIC_API_KEY=sk-ant-your-key-here")
    print("       python3 01_claude_api_intro.py")
    print()
    print("  4. OR add it to your shell profile (~/.zshrc or ~/.bashrc)")
    print("     so you don't have to set it every session.")
    print()
    print("Exiting cleanly — no key, no API call.")
    sys.exit(0)

# ── 2. Create the client ──────────────────────────────────────────────────────
# The Anthropic() client reads ANTHROPIC_API_KEY from the environment
# automatically. Passing api_key= explicitly is also fine.
client = anthropic.Anthropic(api_key=API_KEY)

# ── 3. Send a message ─────────────────────────────────────────────────────────
# The messages API is a list of turns: [{"role": "user", "content": "..."}]
# - model: which Claude version to use (haiku = fast & cheap, great for demos)
# - max_tokens: maximum length of the response (controls cost & speed)
#   1024 tokens ≈ ~750 words — plenty for a short answer
PROMPT = "What are the top 3 trends in AI right now? Answer in 3 bullet points."

print("Sending prompt to Claude...")
print(f"  Model   : claude-haiku-4-5-20251001")
print(f"  Prompt  : {PROMPT}")
print()

# ── 4. Error handling ─────────────────────────────────────────────────────────
# Two common errors to handle:
#   AuthenticationError  → wrong or expired API key
#   APIStatusError       → server error (rate limit, outage, etc.)
try:
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": PROMPT}
        ]
    )

    # The response is a list of content blocks. For text responses,
    # block 0 is always the text. We access it with .content[0].text
    result = message.content[0].text

    print("── Claude's Response ────────────────────────────────────────────────")
    print(result)
    print("─────────────────────────────────────────────────────────────────────")
    print()

    # The response object also tells us how many tokens were used (= cost).
    print(f"Tokens used: {message.usage.input_tokens} input, "
          f"{message.usage.output_tokens} output")

except anthropic.AuthenticationError:
    print("ERROR: Invalid API key.")
    print("Double-check that ANTHROPIC_API_KEY is correct and not expired.")
    sys.exit(1)

except anthropic.APIStatusError as e:
    print(f"ERROR: Claude API returned an error: {e.status_code} — {e.message}")
    sys.exit(1)

print()
print("Done! You just made your first Claude API call.")
