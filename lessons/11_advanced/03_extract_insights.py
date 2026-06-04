"""
Lesson 11-03: Extracting Structured Insights from Articles
===========================================================
TASK: Given an article's text, ask Claude to analyze it and return
structured data as JSON — topic, sentiment, entities, relevance, summary.

WHY JSON output?
  When you scrape 100 articles and want to analyze them programmatically,
  you need structured data — not free-form prose. By asking Claude to
  return JSON, we bridge the gap between unstructured text and a database.

KEY PROMPT ENGINEERING TECHNIQUE — "JSON-only" instruction:
  If you just say "return this as JSON", Claude might still write
  "Here is the JSON:" before the code block. That breaks json.loads().
  The fix: explicitly say "Return ONLY valid JSON, no other text."
  This single instruction eliminates formatting noise reliably.

JSON SCHEMA we ask for:
  {
    "main_topic": "...",
    "sentiment": "positive" | "neutral" | "negative",
    "key_entities": ["company name", "person name", ...],
    "relevance_score": 1-10,
    "one_line_summary": "..."
  }
"""

import sys
import json
from config import ANTHROPIC_API_KEY

# ── 1. Sample articles — hardcoded full text, no network needed ───────────────
SAMPLE_ARTICLES = [
    {
        "id": 1,
        "title": "Nvidia Surpasses $3 Trillion Market Cap on AI Chip Demand",
        "text": (
            "Nvidia's stock climbed 4.2% on Thursday after the chipmaker reported "
            "quarterly data center revenue of $22.6 billion, a 427% increase year-over-year. "
            "CEO Jensen Huang attributed the surge to unprecedented demand from cloud providers "
            "including Amazon Web Services, Microsoft Azure, and Google Cloud, all racing to "
            "build AI training clusters. Nvidia's H100 and H200 GPUs have become the de facto "
            "standard for large language model training. Analysts at Goldman Sachs raised their "
            "price target to $1,400, citing a supply-constrained market where demand will "
            "outpace capacity well into next year. Shares are up 240% year-to-date."
        )
    },
    {
        "id": 2,
        "title": "EU Fines Meta €1.2B for GDPR Violations in Data Transfer Case",
        "text": (
            "The Irish Data Protection Commission handed Meta Platforms a record €1.2 billion "
            "fine on Monday for illegally transferring European users' personal data to US servers "
            "without adequate safeguards, in violation of GDPR Article 46. The ruling, which "
            "follows a five-year investigation, requires Meta to suspend transatlantic data flows "
            "within six months. Meta called the decision 'unjustified and unnecessary' and said "
            "it would appeal immediately. Privacy advocates praised the decision as a landmark "
            "moment for digital rights enforcement. The fine exceeds all previous GDPR penalties "
            "combined and signals that regulators are prepared to enforce data sovereignty rules "
            "against the largest tech companies."
        )
    },
    {
        "id": 3,
        "title": "AI Tutoring App Khan Academy Pilot Shows 40% Score Improvement",
        "text": (
            "A randomized controlled trial across 200 middle schools found that students using "
            "Khanmigo, Khan Academy's AI tutoring assistant, scored 40% higher on standardized "
            "math tests compared to a control group receiving traditional homework help. "
            "The study, published in the Journal of Educational Technology, tracked 8,500 "
            "students over one academic year. Researchers noted the largest gains among students "
            "who had previously been in the bottom quartile. Khan Academy CEO Sal Khan called the "
            "results 'the most encouraging data we've ever seen.' The AI tutor uses Socratic "
            "questioning rather than direct answers, prompting students to reason through problems "
            "step by step. The nonprofit plans to expand the program to 1 million students next year."
        )
    },
]

# ── 2. Build the prompt ───────────────────────────────────────────────────────
# CRITICAL: "Return ONLY valid JSON, no other text."
# Without this, Claude often writes a preamble like "Here is the analysis:"
# which makes json.loads() crash with a JSONDecodeError.
#
# We also specify the exact schema in the prompt, including valid enum values
# for "sentiment". The more specific you are, the more reliable the output.
def build_extraction_prompt(title: str, text: str) -> str:
    return f"""Analyze the following news article and return ONLY valid JSON — no other text, no markdown code fences.

Article title: {title}

Article text:
{text}

Return this exact JSON structure:
{{
  "main_topic": "one short phrase describing the core subject",
  "sentiment": "positive" or "neutral" or "negative",
  "key_entities": ["list", "of", "names", "organizations", "places"],
  "relevance_score": integer from 1 (niche) to 10 (globally significant),
  "one_line_summary": "one sentence, max 20 words"
}}"""

# ── 3. Parse JSON from Claude's response ──────────────────────────────────────
def parse_claude_json(raw_response: str) -> dict:
    """
    Claude should return pure JSON, but as a safety net we strip any
    markdown code fences (```json ... ```) that might slip through.
    """
    text = raw_response.strip()

    # Remove optional ```json ... ``` wrapper
    if text.startswith("```"):
        lines = text.splitlines()
        # Drop first line (```json or ```) and last line (```)
        text = "\n".join(lines[1:-1]).strip()

    return json.loads(text)

# ── 4. Mock responses for fallback ───────────────────────────────────────────
# These mirror exactly what Claude would return — useful for testing the
# downstream parsing/display code without spending API credits.
MOCK_RESPONSES = [
    {
        "main_topic": "Nvidia GPU market dominance and AI chip demand",
        "sentiment": "positive",
        "key_entities": ["Nvidia", "Jensen Huang", "Amazon Web Services",
                         "Microsoft Azure", "Google Cloud", "Goldman Sachs"],
        "relevance_score": 9,
        "one_line_summary": "Nvidia hit $3T market cap as AI chip demand drove record quarterly revenue."
    },
    {
        "main_topic": "GDPR enforcement action against Meta for data transfers",
        "sentiment": "negative",
        "key_entities": ["Meta Platforms", "Irish Data Protection Commission",
                         "GDPR", "EU"],
        "relevance_score": 8,
        "one_line_summary": "Meta fined €1.2B for illegally transferring EU user data to US servers."
    },
    {
        "main_topic": "AI-assisted tutoring improving student math performance",
        "sentiment": "positive",
        "key_entities": ["Khan Academy", "Khanmigo", "Sal Khan",
                         "Journal of Educational Technology"],
        "relevance_score": 7,
        "one_line_summary": "Khan Academy AI tutor boosted middle school math scores by 40% in trial."
    },
]

# ── 5. Check for API key and choose real vs. mock path ────────────────────────
API_KEY = ANTHROPIC_API_KEY
use_real_api = bool(API_KEY) and not API_KEY.startswith("YOUR_")

if not use_real_api:
    print("No ANTHROPIC_API_KEY found — using MOCK responses.\n")
    print("To call the real API:")
    print("  export ANTHROPIC_API_KEY=your-key-here\n")
else:
    try:
        import anthropic
    except ImportError:
        print("ERROR: anthropic not installed. Run: pip3 install anthropic")
        sys.exit(1)
    client = anthropic.Anthropic(api_key=API_KEY)
    print("API key found — will call Claude for real.\n")

# ── 6. Process each article ───────────────────────────────────────────────────
print("=" * 65)
print("  STRUCTURED INSIGHT EXTRACTION")
print("=" * 65)

for i, article in enumerate(SAMPLE_ARTICLES):
    print(f"\n[Article {article['id']}] {article['title']}")
    print("-" * 65)

    if use_real_api:
        prompt = build_extraction_prompt(article["title"], article["text"])
        try:
            response = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )
            raw = response.content[0].text
            insights = parse_claude_json(raw)

        except anthropic.AuthenticationError:
            print("ERROR: Invalid API key.")
            sys.exit(1)
        except anthropic.APIStatusError as e:
            print(f"API error {e.status_code}: {e.message}")
            continue
        except json.JSONDecodeError as e:
            # If Claude returns malformed JSON, we catch it gracefully.
            print(f"WARNING: Could not parse Claude's response as JSON: {e}")
            print(f"Raw response was: {raw[:200]}")
            continue
    else:
        # Use the pre-written mock response matching this article
        insights = MOCK_RESPONSES[i]

    # Pretty-print the structured output
    sentiment_icon = {"positive": "[+]", "neutral": "[~]", "negative": "[-]"}.get(
        insights.get("sentiment", "neutral"), "[?]"
    )
    print(f"  Main topic   : {insights.get('main_topic', 'N/A')}")
    print(f"  Sentiment    : {sentiment_icon} {insights.get('sentiment', 'N/A')}")
    print(f"  Relevance    : {insights.get('relevance_score', 'N/A')} / 10")
    print(f"  Key entities : {', '.join(insights.get('key_entities', []))}")
    print(f"  Summary      : {insights.get('one_line_summary', 'N/A')}")

print()
print("=" * 65)
print("Done processing all articles.")
print()
print("LESSON RECAP — Prompt engineering principles used here:")
print("  1. Say 'Return ONLY valid JSON, no other text'")
print("  2. Provide the exact JSON schema in the prompt")
print("  3. Specify enum values for constrained fields (sentiment)")
print("  4. Use json.loads() + strip markdown fences as a safety net")
