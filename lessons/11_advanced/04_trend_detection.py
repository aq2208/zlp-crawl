"""
Lesson 11-04: Detecting Trends Across Headlines with Claude
============================================================
TASK: Feed 20 news headlines to Claude and ask it to identify the top 3
macro-trends, rated by confidence, with supporting evidence from the headlines.

WHY trend detection?
  A data analyst can spot trends in 5 headlines by eye.
  With 50, 500, or 5000 headlines, that's impossible manually.
  Claude reads all of them in one shot and surfaces the patterns.

PROMPT DESIGN:
  We ask for a JSON ARRAY (not a single object) because we want a list
  of trends. JSON arrays are easy to iterate:
    for trend in trends:
        print(trend["trend_name"])

  We also ask for "supporting_headlines" — this is important because:
  - It makes Claude cite its reasoning (less hallucination)
  - It lets us show the user WHICH headlines drove each trend conclusion
  - It's a form of "show your work" that increases trust in the output
"""

import sys
import json
from config import ANTHROPIC_API_KEY

# ── 1. Sample headlines — 20 items, no API key needed ─────────────────────────
HEADLINES = [
    # AI & Tech
    "OpenAI launches GPT-5 with multimodal reasoning and coding improvements",
    "Google DeepMind's new model scores 90% on medical licensing exam",
    "Microsoft integrates Copilot AI into Windows 12 operating system",
    "Anthropic raises $2.5B, eyes 1 million enterprise API customers",
    "AI startup Mistral valued at $6B after latest funding round",
    # Regulation
    "EU AI Act enforcement begins — high-risk systems face audit requirements",
    "US Senate passes bipartisan AI Transparency and Accountability Act",
    "China introduces mandatory watermarking for AI-generated content",
    "UK regulator launches formal investigation into Big Tech AI dominance",
    "FTC opens antitrust probe into AI foundation model market",
    # Infrastructure & Energy
    "Nvidia's new GB200 chip promises 30x performance over previous generation",
    "Amazon announces $100B data center expansion plan for AI workloads",
    "Microsoft signs nuclear power deal to supply AI data centers by 2028",
    "Data center power demand projected to triple globally by 2030, IEA warns",
    "TSMC breaks ground on second Arizona chip fab amid US supply chain push",
    # Real-world AI deployment
    "Mayo Clinic deploys AI diagnostic tool in 40 emergency departments",
    "Tesla Full Self-Driving reaches 500 million miles of real-world data",
    "JP Morgan reports 30% faster contract review with AI legal assistant",
    "School districts ban AI homework tools — then reverse course within months",
    "WHO publishes first global guidelines on safe deployment of medical AI",
]

# ── 2. Build the prompt ───────────────────────────────────────────────────────
# PROMPT ENGINEERING NOTES:
#   - We number the headlines in the prompt so Claude can refer to them by
#     number in "supporting_headlines" — this makes parsing easier.
#   - We ask for confidence: "high/medium/low" instead of a numeric score.
#     Categorical values are more reliable than asking for a 1-10 that Claude
#     might interpret differently each time.
#   - "Return ONLY a JSON array" — no wrapper object, no preamble text.
#   - We specify the exact field names we want so the output is predictable.

def build_trend_prompt(headlines: list[str]) -> str:
    numbered = "\n".join(f"{i+1}. {h}" for i, h in enumerate(headlines))
    return f"""Analyze these 20 news headlines and identify the top 3 overarching trends.

Headlines:
{numbered}

Return ONLY a valid JSON array — no other text, no markdown code fences.

Each element in the array must have exactly these fields:
{{
  "trend_name": "short descriptive name for the trend",
  "confidence": "high" or "medium" or "low",
  "supporting_headlines": ["exact headline text", "exact headline text", "exact headline text"]
}}

Return exactly 3 trend objects in the array."""

# ── 3. Safe JSON parser (reused from lesson 3) ────────────────────────────────
def parse_claude_json(raw: str):
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1]).strip()
    return json.loads(text)

# ── 4. Mock trend data ────────────────────────────────────────────────────────
# These represent what Claude would realistically return for these headlines.
MOCK_TRENDS = [
    {
        "trend_name": "AI Capabilities Race Accelerating Across Major Labs",
        "confidence": "high",
        "supporting_headlines": [
            "OpenAI launches GPT-5 with multimodal reasoning and coding improvements",
            "Google DeepMind's new model scores 90% on medical licensing exam",
            "Anthropic raises $2.5B, eyes 1 million enterprise API customers"
        ]
    },
    {
        "trend_name": "Governments Worldwide Rushing to Regulate AI",
        "confidence": "high",
        "supporting_headlines": [
            "EU AI Act enforcement begins — high-risk systems face audit requirements",
            "US Senate passes bipartisan AI Transparency and Accountability Act",
            "China introduces mandatory watermarking for AI-generated content"
        ]
    },
    {
        "trend_name": "Massive Infrastructure Investment Required to Power AI",
        "confidence": "medium",
        "supporting_headlines": [
            "Amazon announces $100B data center expansion plan for AI workloads",
            "Microsoft signs nuclear power deal to supply AI data centers by 2028",
            "Data center power demand projected to triple globally by 2030, IEA warns"
        ]
    }
]

# ── 5. Run: real API or mock ──────────────────────────────────────────────────
API_KEY = ANTHROPIC_API_KEY
use_real_api = bool(API_KEY) and not API_KEY.startswith("YOUR_")

if not use_real_api:
    print("No ANTHROPIC_API_KEY found — using MOCK trend data.\n")
    print("Set  export ANTHROPIC_API_KEY=your-key  to use the real API.\n")
    trends = MOCK_TRENDS
else:
    try:
        import anthropic
    except ImportError:
        print("ERROR: run  pip3 install anthropic  first")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=API_KEY)
    prompt = build_trend_prompt(HEADLINES)

    print(f"Sending {len(HEADLINES)} headlines to Claude for trend analysis...\n")

    try:
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        raw = message.content[0].text
        trends = parse_claude_json(raw)
        print(f"Tokens used: {message.usage.input_tokens} in / "
              f"{message.usage.output_tokens} out\n")

    except anthropic.AuthenticationError:
        print("ERROR: Invalid API key.")
        sys.exit(1)
    except anthropic.APIStatusError as e:
        print(f"API error {e.status_code}: {e.message}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"WARNING: Claude returned malformed JSON: {e}")
        print("Falling back to mock data.\n")
        trends = MOCK_TRENDS

# ── 6. Display trends ─────────────────────────────────────────────────────────
CONFIDENCE_ICON = {"high": "HIGH  ", "medium": "MED   ", "low": "LOW   "}

print("=" * 65)
print("  TOP 3 NEWS TRENDS DETECTED BY CLAUDE")
print("=" * 65)

for i, trend in enumerate(trends, start=1):
    confidence = trend.get("confidence", "unknown").lower()
    icon = CONFIDENCE_ICON.get(confidence, "?     ")

    print(f"\nTrend {i}: {trend.get('trend_name', 'N/A')}")
    print(f"  Confidence: [{icon}]")
    print(f"  Supporting headlines:")

    for headline in trend.get("supporting_headlines", []):
        # Truncate long headlines for clean terminal display
        display = headline if len(headline) <= 70 else headline[:67] + "..."
        print(f"    - {display}")

print()
print("=" * 65)
print("LESSON RECAP:")
print("  - Ask Claude for a JSON ARRAY when you want a list of results")
print("  - Request 'supporting_headlines' to make Claude cite evidence")
print("  - Use categorical confidence (high/medium/low) over numeric scores")
print("  - Always wrap parse_claude_json() around json.loads() to strip fences")
