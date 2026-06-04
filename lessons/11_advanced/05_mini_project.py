"""
Lesson 11-05: FINAL PROJECT — AI-Powered News Briefing Pipeline
===============================================================
This is the capstone of the course. It combines every skill you've learned:

  01. HTTP scraping          → Hacker News front page (BeautifulSoup)
  02. RSS parsing            → BBC News feed (xml.etree.ElementTree)
  03. Data combination       → merge into one article list
  04. Claude AI analysis     → 3 separate prompts (summary, trends, sentiment)
  05. Jinja2 HTML report     → professional report with 4 sections
  06. File output            → reports/ai_report.html

If ANTHROPIC_API_KEY is not set, the pipeline still runs end-to-end
using hardcoded mock AI responses. This way you can see the full output
before you have an API key, and test the HTML report generation immediately.

FULL PIPELINE DIAGRAM:
  [HN scrape] ──┐
                ├──→ [article list] ──→ [Claude API] ──→ [Jinja2 HTML] ──→ [file]
  [BBC RSS]  ──┘                         │
                                         ↓ (if no key)
                                      [mock responses]
"""

import os
import sys
import json
from config import ANTHROPIC_API_KEY
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

import requests
from bs4 import BeautifulSoup
from jinja2 import Template

# ═══════════════════════════════════════════════════════════════════════════════
# STEP 1 — COLLECT DATA FROM TWO SOURCES
# ═══════════════════════════════════════════════════════════════════════════════

def scrape_hacker_news() -> list[dict]:
    """
    Scrape the Hacker News front page and return a list of story dicts.
    Returns: [{"title": str, "url": str, "score": int, "source": "Hacker News"}, ...]

    WHY scrape instead of API?
    HN's Firebase API needs one request per story (30+ requests for the front page).
    Scraping the HTML page gets all stories in ONE request.
    """
    print("  [1a] Scraping Hacker News front page...")
    try:
        headers = {"User-Agent": "Mozilla/5.0 (educational crawler)"}
        resp = requests.get("https://news.ycombinator.com/", headers=headers, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        stories = []
        for row in soup.find_all("tr", class_="athing"):
            titleline = row.find("span", class_="titleline")
            if not titleline:
                continue
            link_tag = titleline.find("a")
            title = link_tag.text.strip() if link_tag else ""
            url = link_tag["href"] if link_tag else ""

            # Score lives in the next sibling row
            subtext = row.find_next_sibling("tr")
            score_span = subtext.find("span", class_="score") if subtext else None
            score_text = score_span.text if score_span else "0 points"
            score = int(score_text.split()[0]) if score_text and score_text[0].isdigit() else 0

            if title:
                stories.append({
                    "title": title,
                    "url": url,
                    "score": score,
                    "date": "",
                    "source": "Hacker News",
                })

        print(f"       Collected {len(stories)} HN stories.")
        return stories

    except Exception as e:
        print(f"       WARNING: HN scrape failed ({e}). Using fallback data.")
        # Fallback so the pipeline always has data even if HN is unreachable
        return [
            {"title": "The State of AI in 2025 (sample HN story)", "url": "https://news.ycombinator.com", "score": 542, "date": "", "source": "Hacker News"},
            {"title": "Show HN: I built a self-hosted RSS reader in Go", "url": "https://news.ycombinator.com", "score": 311, "date": "", "source": "Hacker News"},
            {"title": "Understanding LLM tokenization from scratch", "url": "https://news.ycombinator.com", "score": 278, "date": "", "source": "Hacker News"},
            {"title": "Ask HN: What's your morning routine for staying current in tech?", "url": "https://news.ycombinator.com", "score": 203, "date": "", "source": "Hacker News"},
            {"title": "New paper: chain-of-thought prompting doesn't generalize", "url": "https://news.ycombinator.com", "score": 189, "date": "", "source": "Hacker News"},
        ]


def parse_bbc_rss() -> list[dict]:
    """
    Parse the BBC News RSS feed and return a list of article dicts.
    Returns: [{"title": str, "url": str, "score": 0, "date": str, "source": "BBC News"}, ...]
    """
    print("  [1b] Fetching BBC News RSS feed...")
    try:
        req = urllib.request.Request(
            "https://feeds.bbci.co.uk/news/rss.xml",
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            raw_xml = response.read()

        root = ET.fromstring(raw_xml)
        channel = root.find("channel")
        items = channel.findall("item") if channel is not None else []

        articles = []
        for item in items[:15]:  # take top 15 BBC stories
            def txt(tag):
                el = item.find(tag)
                return el.text.strip() if el is not None and el.text else ""

            articles.append({
                "title": txt("title"),
                "url": txt("link"),
                "score": 0,   # RSS has no score; use 0 as placeholder
                "date": txt("pubDate"),
                "source": "BBC News",
            })

        print(f"       Collected {len(articles)} BBC articles.")
        return articles

    except Exception as e:
        print(f"       WARNING: BBC RSS fetch failed ({e}). Using fallback data.")
        return [
            {"title": "World leaders meet at emergency UN climate summit", "url": "https://bbc.com", "score": 0, "date": "Today", "source": "BBC News"},
            {"title": "European markets rally on positive inflation data", "url": "https://bbc.com", "score": 0, "date": "Today", "source": "BBC News"},
            {"title": "Scientists discover potential new treatment for Alzheimer's", "url": "https://bbc.com", "score": 0, "date": "Today", "source": "BBC News"},
            {"title": "Tech layoffs continue as AI reshapes workforce demand", "url": "https://bbc.com", "score": 0, "date": "Today", "source": "BBC News"},
            {"title": "Record heatwave hits southern Europe for third consecutive week", "url": "https://bbc.com", "score": 0, "date": "Today", "source": "BBC News"},
        ]


# ═══════════════════════════════════════════════════════════════════════════════
# STEP 2 — COMBINE INTO ONE LIST
# ═══════════════════════════════════════════════════════════════════════════════

def combine_articles(hn_stories: list[dict], bbc_articles: list[dict]) -> list[dict]:
    """Merge both source lists into one unified article list."""
    combined = hn_stories + bbc_articles
    print(f"\n  [2]  Combined {len(hn_stories)} HN + {len(bbc_articles)} BBC "
          f"= {len(combined)} articles total.")
    return combined


# ═══════════════════════════════════════════════════════════════════════════════
# STEP 3 — CLAUDE AI ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

# These mock responses are used when no API key is set.
# They are realistic enough to demonstrate the full pipeline output.
MOCK_SUMMARY = """\
• **AI dominates the technology agenda**: Multiple stories across both sources
  cover AI model releases, infrastructure investment, and workforce impact,
  suggesting AI adoption has moved from hype to mainstream business priority.

• **Macro risks create market uncertainty**: Climate events, geopolitical summits,
  and inflation data are shaping financial markets and policy decisions globally,
  with investors watching central bank signals closely.

• **Human ingenuity continues to advance science**: From Alzheimer's research to
  open-source developer tools, today's news reflects ongoing progress in medicine,
  software, and community-driven innovation."""

MOCK_TRENDS = [
    {
        "trend_name": "AI Reshaping Work and Technology",
        "confidence": "high",
        "evidence": "Multiple HN stories on LLM tooling, BBC coverage of tech layoffs driven by automation, enterprise AI deployments."
    },
    {
        "trend_name": "Climate and Energy Crisis Intensifying",
        "confidence": "high",
        "evidence": "European heatwave record, UN climate emergency summit, nuclear/data center power demand stories."
    },
    {
        "trend_name": "Global Economic Rebalancing",
        "confidence": "medium",
        "evidence": "Market rally on inflation data, central bank policy signals, shifting supply chains reported across sources."
    }
]

MOCK_SENTIMENT = {
    "sentiment": "neutral",
    "reason": "Today's news is a balanced mix of technological optimism (AI advances, scientific breakthroughs) and ongoing concerns (climate, economic uncertainty, workforce disruption), resulting in an overall neutral tone."
}


def call_claude(client, prompt: str, max_tokens: int = 512) -> str:
    """Send a prompt to Claude and return the text response."""
    # client is already an anthropic.Anthropic() instance passed from the caller
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text


def parse_json_safe(raw: str):
    """Parse JSON from Claude, stripping markdown fences if present."""
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1]).strip()
    return json.loads(text)


def analyze_with_claude(articles: list[dict]) -> tuple[str, list[dict], dict, bool]:
    """
    Send three prompts to Claude:
      1. Executive summary (3 bullet points)
      2. Top 3 trends (JSON array)
      3. Overall sentiment (JSON object)

    Returns (summary, trends, sentiment, api_used_bool)
    Falls back to mock data if no key is set.
    """
    import anthropic

    API_KEY = ANTHROPIC_API_KEY

    if not API_KEY or API_KEY.startswith("YOUR_"):
        print("\n  [3]  No API key — using mock AI responses.")
        return MOCK_SUMMARY, MOCK_TRENDS, MOCK_SENTIMENT, False

    print("\n  [3]  Calling Claude API (3 prompts)...")

    try:
        client = anthropic.Anthropic(api_key=API_KEY)

        # Build a compact article list for the prompts
        # We keep it to title only to minimise token cost
        article_lines = "\n".join(
            f"- [{art['source']}] {art['title']}" for art in articles
        )
        n = len(articles)

        # ── Prompt 1: Executive summary ───────────────────────────────────────
        print("       Prompt 1/3: executive summary...")
        p1 = (
            f"You are a news analyst. Here are {n} articles from today:\n\n"
            f"{article_lines}\n\n"
            "Write a 3-bullet executive briefing that captures the most important "
            "themes across ALL these articles. Each bullet should be one sentence. "
            "Start each bullet with a bold theme label, like '• **Theme Name**: ...'"
        )
        summary = call_claude(client, p1, max_tokens=512)

        # ── Prompt 2: Top trends as JSON ──────────────────────────────────────
        print("       Prompt 2/3: trend detection...")
        p2 = (
            f"Analyze these {n} news headlines:\n\n{article_lines}\n\n"
            "Identify the top 3 trends. Return ONLY a valid JSON array, no other text.\n"
            "Each element must have:\n"
            '  {"trend_name": "...", "confidence": "high|medium|low", "evidence": "one sentence"}\n'
            "Return exactly 3 objects."
        )
        raw_trends = call_claude(client, p2, max_tokens=512)
        try:
            trends = parse_json_safe(raw_trends)
        except json.JSONDecodeError:
            print("       WARNING: trend JSON parse failed — using mock trends.")
            trends = MOCK_TRENDS

        # ── Prompt 3: Sentiment as JSON ───────────────────────────────────────
        print("       Prompt 3/3: sentiment analysis...")
        p3 = (
            f"Based on these {n} news headlines:\n\n{article_lines}\n\n"
            "What is the overall sentiment of today's news?\n"
            "Return ONLY valid JSON, no other text:\n"
            '{"sentiment": "positive" or "neutral" or "negative", "reason": "one sentence"}'
        )
        raw_sentiment = call_claude(client, p3, max_tokens=256)
        try:
            sentiment = parse_json_safe(raw_sentiment)
        except json.JSONDecodeError:
            print("       WARNING: sentiment JSON parse failed — using mock sentiment.")
            sentiment = MOCK_SENTIMENT

        print("       All 3 Claude prompts completed.")
        return summary, trends, sentiment, True

    except anthropic.AuthenticationError:
        print("  ERROR: Invalid API key. Falling back to mock data.")
        return MOCK_SUMMARY, MOCK_TRENDS, MOCK_SENTIMENT, False

    except anthropic.APIStatusError as e:
        print(f"  ERROR: Claude API {e.status_code}. Falling back to mock data.")
        return MOCK_SUMMARY, MOCK_TRENDS, MOCK_SENTIMENT, False


# ═══════════════════════════════════════════════════════════════════════════════
# STEP 4 — GENERATE HTML REPORT WITH JINJA2
# ═══════════════════════════════════════════════════════════════════════════════

# We embed the full HTML+CSS template as a Python string.
# This keeps the project self-contained — no separate template file needed.
# Jinja2 uses {{ variable }} for values and {% for / if %} for logic.

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ report_title }}</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #f0f2f5;
      color: #2d3748;
      line-height: 1.6;
    }

    /* ── Dark header ── */
    header {
      background: linear-gradient(135deg, #1a202c 0%, #2d3748 100%);
      color: #fff;
      padding: 36px 48px 32px;
      border-bottom: 4px solid #4299e1;
    }
    header h1 { font-size: 1.9rem; font-weight: 700; letter-spacing: -0.5px; }
    header .meta {
      margin-top: 8px;
      opacity: 0.65;
      font-size: 0.85rem;
      display: flex;
      gap: 20px;
    }
    header .meta span::before { content: "• "; }
    header .meta span:first-child::before { content: ""; }

    /* ── Layout ── */
    main { max-width: 1000px; margin: 36px auto; padding: 0 24px 60px; }

    section { margin-bottom: 40px; }

    h2 {
      font-size: 1.15rem;
      font-weight: 700;
      color: #1a202c;
      margin-bottom: 16px;
      padding-bottom: 8px;
      border-bottom: 2px solid #4299e1;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    /* ── Executive summary ── */
    .summary-box {
      background: #fff;
      border-radius: 10px;
      padding: 24px 28px;
      box-shadow: 0 1px 6px rgba(0,0,0,.08);
      white-space: pre-line;
      line-height: 1.8;
      font-size: 0.95rem;
    }

    /* ── Trend cards ── */
    .trend-grid {
      display: flex;
      gap: 18px;
      flex-wrap: wrap;
    }
    .trend-card {
      flex: 1 1 260px;
      background: #fff;
      border-radius: 10px;
      padding: 20px 22px;
      box-shadow: 0 1px 6px rgba(0,0,0,.08);
      border-top: 4px solid #4299e1;
    }
    .trend-card.confidence-high  { border-top-color: #48bb78; }
    .trend-card.confidence-medium{ border-top-color: #ed8936; }
    .trend-card.confidence-low   { border-top-color: #fc8181; }

    .trend-card h3 { font-size: 1rem; font-weight: 700; margin-bottom: 8px; }
    .trend-card .badge {
      display: inline-block;
      font-size: 0.7rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      padding: 2px 8px;
      border-radius: 20px;
      margin-bottom: 10px;
    }
    .confidence-high  .badge { background: #c6f6d5; color: #276749; }
    .confidence-medium .badge { background: #feebc8; color: #7b341e; }
    .confidence-low   .badge { background: #fed7d7; color: #742a2a; }
    .trend-card .evidence { font-size: 0.85rem; color: #718096; }

    /* ── Sentiment badge ── */
    .sentiment-row {
      display: flex;
      align-items: flex-start;
      gap: 20px;
      background: #fff;
      border-radius: 10px;
      padding: 22px 26px;
      box-shadow: 0 1px 6px rgba(0,0,0,.08);
    }
    .sentiment-indicator {
      flex-shrink: 0;
      width: 80px;
      height: 80px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 2rem;
      font-weight: 900;
    }
    .sentiment-positive { background: #c6f6d5; color: #276749; }
    .sentiment-neutral  { background: #e2e8f0; color: #4a5568; }
    .sentiment-negative { background: #fed7d7; color: #742a2a; }
    .sentiment-text h3 { font-size: 1.1rem; font-weight: 700; margin-bottom: 6px; }
    .sentiment-text p  { font-size: 0.9rem; color: #718096; }

    /* ── Articles table ── */
    .table-wrap {
      background: #fff;
      border-radius: 10px;
      overflow: hidden;
      box-shadow: 0 1px 6px rgba(0,0,0,.08);
    }
    table { width: 100%; border-collapse: collapse; }
    thead th {
      background: #2d3748;
      color: #fff;
      padding: 11px 16px;
      text-align: left;
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
    }
    tbody td {
      padding: 10px 16px;
      font-size: 0.85rem;
      border-bottom: 1px solid #edf2f7;
      vertical-align: top;
    }
    tbody tr:last-child td { border-bottom: none; }
    tbody tr:nth-child(even) td { background: #f7fafc; }
    tbody tr:hover td { background: #ebf8ff; }

    .source-badge {
      display: inline-block;
      font-size: 0.7rem;
      font-weight: 600;
      padding: 2px 7px;
      border-radius: 12px;
      white-space: nowrap;
    }
    .source-hn  { background: #fff0e6; color: #c05621; }
    .source-bbc { background: #ebf8ff; color: #2b6cb0; }

    .score-pill {
      display: inline-block;
      font-size: 0.75rem;
      font-weight: 700;
      color: #4299e1;
    }

    a { color: #4299e1; text-decoration: none; }
    a:hover { text-decoration: underline; }

    /* ── Footer ── */
    footer {
      text-align: center;
      padding: 24px;
      font-size: 0.8rem;
      color: #a0aec0;
      border-top: 1px solid #e2e8f0;
      margin-top: 20px;
    }
  </style>
</head>
<body>

<header>
  <h1>{{ report_title }}</h1>
  <div class="meta">
    <span>{{ report_date }}</span>
    <span>{{ total_articles }} articles</span>
    <span>AI analysis: {{ "Yes — Claude claude-haiku-4-5-20251001" if api_used else "Mock data (set ANTHROPIC_API_KEY to enable)" }}</span>
  </div>
</header>

<main>

  <!-- ── Section 1: Executive Summary ─────────────────────────────────── -->
  <section>
    <h2>Executive Summary</h2>
    <div class="summary-box">{{ summary }}</div>
  </section>

  <!-- ── Section 2: Top Trends ─────────────────────────────────────────── -->
  <section>
    <h2>Top Trends</h2>
    <div class="trend-grid">
      {% for trend in trends %}
      <div class="trend-card confidence-{{ trend.confidence }}">
        <div class="badge">{{ trend.confidence }} confidence</div>
        <h3>{{ trend.trend_name }}</h3>
        <p class="evidence">{{ trend.evidence }}</p>
      </div>
      {% endfor %}
    </div>
  </section>

  <!-- ── Section 3: Sentiment ───────────────────────────────────────────── -->
  <section>
    <h2>Overall Sentiment</h2>
    <div class="sentiment-row">
      <div class="sentiment-indicator sentiment-{{ sentiment.sentiment }}">
        {% if sentiment.sentiment == "positive" %}+{% elif sentiment.sentiment == "negative" %}-{% else %}~{% endif %}
      </div>
      <div class="sentiment-text">
        <h3>{{ sentiment.sentiment | capitalize }}</h3>
        <p>{{ sentiment.reason }}</p>
      </div>
    </div>
  </section>

  <!-- ── Section 4: Articles Table ─────────────────────────────────────── -->
  <section>
    <h2>All Articles ({{ total_articles }} total)</h2>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Title</th>
            <th>Source</th>
            <th>Score / Date</th>
          </tr>
        </thead>
        <tbody>
          {% for art in articles %}
          <tr>
            <td>{{ loop.index }}</td>
            <td>
              {% if art.url %}
                <a href="{{ art.url }}" target="_blank">{{ art.title }}</a>
              {% else %}
                {{ art.title }}
              {% endif %}
            </td>
            <td>
              {% if art.source == "Hacker News" %}
                <span class="source-badge source-hn">HN</span>
              {% else %}
                <span class="source-badge source-bbc">BBC</span>
              {% endif %}
            </td>
            <td>
              {% if art.score %}
                <span class="score-pill">&#9650; {{ art.score }}</span>
              {% elif art.date %}
                {{ art.date[:16] if art.date|length > 16 else art.date }}
              {% else %}
                —
              {% endif %}
            </td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </section>

</main>

<footer>Powered by Claude AI &nbsp;|&nbsp; Generated with Python + BeautifulSoup + Jinja2</footer>

</body>
</html>"""


def generate_html_report(
    articles: list[dict],
    summary: str,
    trends: list[dict],
    sentiment: dict,
    api_used: bool,
    report_date: str,
) -> str:
    """Render the Jinja2 HTML template and return the HTML string."""
    template = Template(HTML_TEMPLATE)
    return template.render(
        report_title=f"AI-Powered News Briefing — {report_date}",
        report_date=report_date,
        total_articles=len(articles),
        api_used=api_used,
        summary=summary,
        trends=trends,
        sentiment=sentiment,
        articles=articles,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# STEP 5 & 6 — SAVE REPORT AND PRINT SUMMARY
# ═══════════════════════════════════════════════════════════════════════════════

def save_report(html: str, path: str) -> None:
    """Write the HTML string to disk, creating parent directories if needed."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN — ORCHESTRATE ALL STEPS
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    report_date = datetime.now().strftime("%Y-%m-%d")
    output_path = "reports/ai_report.html"

    print("=" * 65)
    print("  AI-POWERED NEWS BRIEFING PIPELINE")
    print("=" * 65)
    print()

    # Step 1: Collect data
    print("[STEP 1] Collecting articles from 2 sources...")
    hn_stories   = scrape_hacker_news()
    bbc_articles = parse_bbc_rss()

    # Step 2: Combine
    print("\n[STEP 2] Combining sources...")
    articles = combine_articles(hn_stories, bbc_articles)

    # Step 3: AI analysis (real or mock)
    print("\n[STEP 3] Running AI analysis...")
    # We import anthropic here so the rest of the script still works
    # if the library isn't installed (it's only needed for the real API path).
    try:
        import anthropic as _anthropic_check  # noqa: F401
        _anthropic_available = True
    except ImportError:
        _anthropic_available = False

    if _anthropic_available:
        summary, trends, sentiment, api_used = analyze_with_claude(articles)
    else:
        print("  anthropic library not installed — using mock AI responses.")
        print("  To install: pip3 install anthropic")
        summary, trends, sentiment, api_used = MOCK_SUMMARY, MOCK_TRENDS, MOCK_SENTIMENT, False

    # Step 4 & 5: Generate and save HTML report
    print("\n[STEP 4] Generating HTML report...")
    html = generate_html_report(articles, summary, trends, sentiment, api_used, report_date)

    print(f"[STEP 5] Saving report...")
    save_report(html, output_path)

    # Step 6: Summary
    print()
    print("=" * 65)
    print("  PIPELINE COMPLETE — SUMMARY")
    print("=" * 65)
    print(f"  Sources crawled   : Hacker News + BBC News RSS")
    print(f"  HN stories        : {len(hn_stories)}")
    print(f"  BBC articles      : {len(bbc_articles)}")
    print(f"  Total articles    : {len(articles)}")
    print(f"  Claude API used   : {'Yes (real responses)' if api_used else 'No  (mock responses)'}")
    print(f"  Report saved to   : {output_path}")
    print(f"  Report size       : {len(html):,} bytes")
    print()
    print("  Open the report in your browser:")
    print(f"    open {output_path}          (macOS)")
    print(f"    start {output_path}         (Windows)")
    print("=" * 65)


if __name__ == "__main__":
    main()
