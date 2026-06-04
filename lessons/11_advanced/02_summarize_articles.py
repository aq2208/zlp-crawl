"""
Lesson 11-02: Summarizing Multiple Articles with Claude
=======================================================
TASK: Given a list of news articles (title + snippet), ask Claude to
identify the key themes across all of them and return a 3-bullet summary.

WHY summarize with AI instead of just reading?
  - 10 articles × ~200 words each = 2000 words to skim manually
  - Claude can read all 10 and produce a 3-line briefing in seconds
  - This is "abstractive summarization" — not just extracting sentences,
    but synthesizing a new summary that captures the overall picture

PROMPT ENGINEERING TIP:
  Be explicit about the desired output FORMAT in your prompt.
  "Summarize in 3 bullet points" is much better than just "Summarize."
  The model follows format instructions very reliably.
"""

import sys
from config import ANTHROPIC_API_KEY

# ── 1. Sample news articles — hardcoded, no API needed for the data ───────────
# In a real project these would come from scraping or an RSS feed.
# Each article is a dict with "title" and "snippet" (first sentence or two).
SAMPLE_ARTICLES = [
    {
        "title": "OpenAI announces GPT-5 with improved reasoning capabilities",
        "snippet": "OpenAI's latest model shows dramatic improvements in math, coding, "
                   "and multi-step reasoning tasks, outperforming all prior benchmarks."
    },
    {
        "title": "Google DeepMind releases new protein folding breakthrough",
        "snippet": "AlphaFold 3 can now predict how proteins interact with DNA and small "
                   "molecules, accelerating drug discovery pipelines worldwide."
    },
    {
        "title": "EU AI Act comes into force — what companies must do by 2026",
        "snippet": "High-risk AI systems now require transparency reports, human oversight "
                   "mechanisms, and bias audits under the new European regulation."
    },
    {
        "title": "Nvidia posts record quarterly revenue driven by AI chip demand",
        "snippet": "Data center GPU sales grew 427% year-over-year as hyperscalers race to "
                   "build AI training infrastructure, pushing Nvidia's market cap past $3T."
    },
    {
        "title": "Hospitals test AI models for early cancer detection in scans",
        "snippet": "A clinical trial across 12 hospitals found AI-assisted radiology reduced "
                   "false negatives by 18% compared to human-only review of CT scans."
    },
    {
        "title": "AI coding assistants now used by 60% of professional developers",
        "snippet": "Stack Overflow's annual survey shows majority adoption of tools like "
                   "GitHub Copilot, with 75% of users reporting faster first drafts."
    },
    {
        "title": "Anthropic raises $2.5B to scale Claude AI assistant",
        "snippet": "The funding will go toward model research, safety work, and expanding "
                   "Claude's enterprise API to new industries including finance and legal."
    },
    {
        "title": "AI-generated deepfakes pose growing election interference risk",
        "snippet": "Researchers documented over 3,000 AI-generated political videos in the "
                   "past six months, prompting calls for mandatory disclosure labels."
    },
    {
        "title": "Self-driving trucks begin commercial freight routes in Texas",
        "snippet": "Aurora Innovation launched driverless 18-wheelers on a Dallas-Houston "
                   "corridor, marking the first fully commercial autonomous trucking service."
    },
    {
        "title": "AI tutoring apps show 40% improvement in student math scores",
        "snippet": "A randomized study across 200 schools found personalized AI tutoring "
                   "outperformed traditional homework help, particularly for struggling students."
    },
]

# ── 2. Format articles into a text block for the prompt ───────────────────────
# We number the articles and include both title and snippet.
# The more context Claude gets, the better it can identify cross-cutting themes.
def format_articles_for_prompt(articles: list[dict]) -> str:
    lines = []
    for i, art in enumerate(articles, start=1):
        lines.append(f"{i}. {art['title']}")
        lines.append(f"   {art['snippet']}")
        lines.append("")  # blank line between articles for readability
    return "\n".join(lines)

# ── 3. Build the prompt ───────────────────────────────────────────────────────
# PROMPT DESIGN DECISION:
#   We explicitly ask for "3 bullet points" to keep the output focused.
#   We also say "key themes" rather than just "summarize" — this guides Claude
#   to look for PATTERNS across articles, not just recap each one.
articles_text = format_articles_for_prompt(SAMPLE_ARTICLES)

PROMPT = (
    "Here are 10 news article titles and snippets. "
    "Summarize the key themes in 3 bullet points:\n\n"
    + articles_text
)

# ── 4. Check for API key ──────────────────────────────────────────────────────
API_KEY = ANTHROPIC_API_KEY

if not API_KEY or API_KEY.startswith("YOUR_"):
    # FALLBACK: No key set — print a mock response so the student can see
    # what the output would look like before they have a key.
    print("No ANTHROPIC_API_KEY found — showing MOCK response.\n")
    print("To call the real API, run:")
    print("  export ANTHROPIC_API_KEY=your-key-here")
    print()
    print("── Articles sent to Claude (preview) ────────────────────────────────")
    print(articles_text[:400] + "...")
    print()

    MOCK_RESPONSE = """\
• **AI capability expansion**: Multiple frontier labs (OpenAI, Google DeepMind, Anthropic) \
released major model and research milestones this week, spanning reasoning, protein \
structure prediction, and enterprise deployment — signaling that the core AI arms race \
is accelerating rather than plateauing.

• **AI entering high-stakes domains**: Healthcare (cancer detection), transportation \
(autonomous trucks), and education (tutoring) all saw real-world deployments with \
measurable outcomes, suggesting AI is moving from demos to production systems that \
affect people's daily lives.

• **Governance and risks catching up**: The EU AI Act enforcement timeline, deepfake \
election interference concerns, and record chip investment all point to a maturing \
industry where regulation, safety, and infrastructure are now as prominent as pure \
technical progress."""

    print("── Mock Claude Summary ──────────────────────────────────────────────")
    print(MOCK_RESPONSE)
    print("─────────────────────────────────────────────────────────────────────")
    sys.exit(0)

# ── 5. Real API call ──────────────────────────────────────────────────────────
try:
    import anthropic
except ImportError:
    print("ERROR: anthropic library not installed. Run: pip3 install anthropic")
    sys.exit(1)

client = anthropic.Anthropic(api_key=API_KEY)

print(f"Sending {len(SAMPLE_ARTICLES)} articles to Claude for summarization...")
print()

try:
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,  # summary should be short — 512 tokens is plenty
        messages=[{"role": "user", "content": PROMPT}]
    )
    result = message.content[0].text

    print("── Claude's Summary ─────────────────────────────────────────────────")
    print(result)
    print("─────────────────────────────────────────────────────────────────────")
    print(f"\nTokens used: {message.usage.input_tokens} in / {message.usage.output_tokens} out")

except anthropic.AuthenticationError:
    print("ERROR: Invalid API key. Check your ANTHROPIC_API_KEY.")
    sys.exit(1)

except anthropic.APIStatusError as e:
    print(f"ERROR: API error {e.status_code}: {e.message}")
    sys.exit(1)
