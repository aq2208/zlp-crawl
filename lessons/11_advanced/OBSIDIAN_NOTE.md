# AI Summarization with Claude API

> **Copy into vault:** `Data Engineering/07 - Advanced/AI Summarization with Claude API.md`

---

## What is the Claude API?

The Claude API lets you send text to Anthropic's Claude AI model and receive a generated response. In a data pipeline, this transforms unstructured text (news articles, scraped content) into structured insights automatically.

---

## Setup

```bash
pip3 install anthropic

# Set your API key as an environment variable (never hardcode it)
export ANTHROPIC_API_KEY=sk-ant-your-key-here   # macOS / Linux
set ANTHROPIC_API_KEY=sk-ant-your-key-here       # Windows CMD
```

Get a key at: https://console.anthropic.com/

---

## The Core Message Pattern

```python
import anthropic, os

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

message = client.messages.create(
    model="claude-haiku-4-5-20251001",   # fast + cheap — good for demos
    max_tokens=1024,                      # max length of response
    messages=[
        {"role": "user", "content": "your prompt here"}
    ]
)

result = message.content[0].text   # the AI's text response
```

`max_tokens` controls both cost and response length. Start low (512) and increase if responses are getting cut off.

---

## Error Handling

Always wrap API calls in try/except. Two errors matter most:

```python
import anthropic

try:
    message = client.messages.create(...)
    result = message.content[0].text

except anthropic.AuthenticationError:
    # Wrong or expired API key
    print("Check your ANTHROPIC_API_KEY")

except anthropic.APIStatusError as e:
    # Rate limit, server error, etc.
    print(f"API error {e.status_code}: {e.message}")
```

---

## Prompt Engineering Patterns

### 1. Summarization — specify format explicitly

```python
prompt = """Here are 10 news articles. Summarize the key themes in 3 bullet points.
Start each bullet with a bold label like '• **Theme**: ...'

{articles_text}"""
```

"3 bullet points" is far more reliable than just "summarize." The more specific the format instruction, the more predictable the output.

### 2. JSON extraction — demand pure JSON

```python
prompt = """Analyze this article and return ONLY valid JSON, no other text.

Article: {text}

Return this exact structure:
{
  "main_topic": "...",
  "sentiment": "positive" or "neutral" or "negative",
  "key_entities": ["name1", "name2"],
  "relevance_score": 1-10,
  "one_line_summary": "..."
}"""
```

The phrase **"Return ONLY valid JSON, no other text"** is critical. Without it, Claude may add a preamble like "Here is the JSON:" which breaks `json.loads()`.

### 3. Trend detection — ask for JSON array + evidence

```python
prompt = """Analyze these headlines and identify the top 3 trends.
Return ONLY a valid JSON array of exactly 3 objects:
[
  {
    "trend_name": "...",
    "confidence": "high" or "medium" or "low",
    "supporting_headlines": ["headline1", "headline2"]
  }
]"""
```

Asking Claude to cite `supporting_headlines` is a "show your work" technique — it reduces hallucination and builds trust in the output.

---

## Parsing JSON from Claude

Claude should return pure JSON, but as a safety net, strip markdown code fences:

```python
import json

def parse_claude_json(raw: str):
    text = raw.strip()
    # Remove optional ```json ... ``` wrapper
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1]).strip()
    return json.loads(text)
```

Always catch `json.JSONDecodeError` separately from API errors — they have different causes and fixes.

---

## Model Choice

| Model | Speed | Cost | Best for |
|---|---|---|---|
| `claude-haiku-4-5-20251001` | Very fast | Cheapest | Demos, high-volume extraction |
| `claude-sonnet-4-5` | Fast | Mid | Production summarization |
| `claude-opus-4-5` | Slower | Most expensive | Complex reasoning, nuanced analysis |

For a crawling course, **haiku** is the right default — it's fast enough for real-time use and costs roughly 10x less than Opus.

---

## The Full Pipeline Architecture

```
[HN scrape]  ──┐
               ├──→ article list ──→ Claude (3 prompts) ──→ Jinja2 HTML ──→ file
[BBC RSS]    ──┘                      ↓ (no API key)
                                   mock responses
```

Three Claude prompts with clear purposes:
1. **Summary prompt** → free-form text (bullet points for humans to read)
2. **Trends prompt** → JSON array (machine-readable, rendered as cards)
3. **Sentiment prompt** → JSON object (drives colored badge in report)

Each prompt is designed so it can fail independently — the pipeline keeps running.

---

## Fallback Pattern (for demos without a key)

```python
API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

if not API_KEY:
    summary = MOCK_SUMMARY   # hardcoded realistic response
    trends  = MOCK_TRENDS
    api_used = False
else:
    summary, trends, api_used = call_claude(articles)
```

This pattern lets students run the full pipeline end-to-end before they have an API key, so they can see the HTML report and understand the output format first.

---

## Key Takeaways

- API key → environment variable, never hardcoded in source files
- `message.content[0].text` is always the text response
- `max_tokens` controls both cost and whether responses get cut off
- Saying "Return ONLY valid JSON" in the prompt is essential for machine-parseable output
- Provide the exact JSON schema in the prompt — don't leave field names ambiguous
- Use categorical values (high/medium/low) instead of numeric scores for reliability
- Always have mock fallback data so your pipeline runs without an API key

---

## Links

- [[BeautifulSoup]]
- [[HTTP & Requests]]
- [[JSON & CSV]]
- [[Jinja2 HTML Reports]]
- [[RSS Parsing]]

## Practice code

`zlp-crawl/lessons/11_advanced/`
