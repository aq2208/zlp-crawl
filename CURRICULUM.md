# Data Crawling & Analysis — Learning Curriculum

This document is the source of truth for the learning plan. Update it as sessions are completed.

---

## Goal

Build a full pipeline:
**Crawl** data from multiple sources → **Analyze** → **Generate reports** (Markdown/HTML)

Sources: web pages, news sites, social media (Reddit, YouTube, Threads), Jira tickets
User level: knows basic Python (variables, loops, functions)

---

## Project Structure

```
zlp-crawl/
├── CURRICULUM.md             ← this file
├── requirements.txt
├── lessons/                  # code written during each lesson
│   ├── 01_html_basics/
│   ├── 02_requests/
│   ├── 03_beautifulsoup/
│   ├── 04_data_storage/
│   ├── 05_pandas/
│   ├── 06_visualization/
│   ├── 07_report_generation/
│   ├── 08_news_api/
│   ├── 09_social_media/
│   ├── 10_jira_api/
│   └── 11_advanced/
├── projects/                 # real working crawlers built after lessons
│   ├── news_crawler/
│   ├── jira_crawler/
│   └── report_generator/
└── reports/                  # output reports (markdown/HTML)
```

---

## Libraries

```
requests            # download web pages
beautifulsoup4      # parse HTML
pandas              # data analysis
matplotlib          # static charts
plotly              # interactive charts
jinja2              # HTML report templates
httpx               # async HTTP (faster multi-page crawling)
anthropic           # Claude API for AI summarization
praw                # Reddit API
google-api-python-client  # YouTube Data API
```

Install all at once:
```bash
pip3 install -r requirements.txt
```

---

## Curriculum

Each phase = one or more teaching sessions with Claude.
After each session: run the code, then copy `OBSIDIAN_NOTE.md` into your vault.

### Phase 1 — How the Web Works `[DONE]`
**Folder:** `lessons/01_html_basics/`
- What is HTTP, HTML, CSS
- Status codes (200, 404, 403, 429)
- How to inspect a webpage with DevTools
- `requests.get()`, `response.status_code`, `response.text`
- BeautifulSoup: `find()`, `find_all()`, `select()`, tree navigation
- Encoding fix: `response.encoding = "utf-8"`

**Scripts:**
- `01_what_is_html.py` — download raw HTML, print status code
- `02_html_structure.py` — parse with BeautifulSoup, extract titles & prices
- `03_finding_elements.py` — 4 ways to find elements

**Obsidian note:** `Data Engineering/00 - Fundamentals/HTTP & HTML Basics.md`

---

### Phase 2 — Scraping a Full Page (BeautifulSoup deep dive) `[DONE]`
**Folder:** `lessons/03_beautifulsoup/`
- Extracting all books from one page into a clean list of dicts
- Handling missing elements safely
- Cleaning data (strip whitespace, convert price string to float)

**Mini-project:** scrape all 20 books on page 1 → print as a table

**Obsidian note:** `Data Engineering/01 - Web Scraping/BeautifulSoup.md`

---

### Phase 3 — Data Storage `[DONE]`
**Folder:** `lessons/04_data_storage/`
- Save to JSON (`json.dump`)
- Save to CSV (`csv.DictWriter` and `pandas.to_csv`)
- Intro to SQLite (`sqlite3` module)

**Mini-project:** save scraped books to `books.csv` and `books.db`

**Obsidian note:** `Data Engineering/02 - Data Storage/JSON & CSV.md`

---

### Phase 4 — Crawling Multiple Pages (Pagination) `[DONE]`
**Folder:** `lessons/02_requests/`
- Pagination patterns: `?page=1` URL pattern vs. "next" button
- Polite crawling: `time.sleep()`, User-Agent headers
- `robots.txt` — what it is and why to respect it
- Loop through all 50 pages of `books.toscrape.com`

**Mini-project:** crawl ALL pages → save full dataset to CSV

**Obsidian notes:**
- `Data Engineering/01 - Web Scraping/Handling Pagination.md`
- `Data Engineering/01 - Web Scraping/Crawling Etiquette & robots.txt.md`

---

### Phase 5 — Data Analysis with pandas `[DONE]`
**Folder:** `lessons/05_pandas/`
- Load CSV into a DataFrame
- Filter, sort, group (`groupby`)
- Descriptive stats: mean, median, min, max, count
- Detect trends over categories

**Mini-project:** analyze books dataset — most expensive category, rating distribution, cheapest genre

**Obsidian note:** `Data Engineering/03 - Data Analysis/pandas.md`

---

### Phase 6 — Visualization `[DONE]`
**Folder:** `lessons/06_visualization/`
- `matplotlib`: bar chart, line chart, histogram
- `plotly`: interactive versions of the same charts
- Save charts as images (for embedding in reports)

**Mini-project:** chart book prices by category, ratings histogram

**Obsidian notes:**
- `Data Engineering/04 - Visualization/matplotlib.md`
- `Data Engineering/04 - Visualization/plotly.md`

---

### Phase 7 — Report Generation `[DONE]`
**Folder:** `lessons/07_report_generation/`
- Write a Markdown report with embedded charts (base64 images)
- Use `jinja2` to template an HTML report
- Structure: executive summary → data table → charts → conclusions

**Mini-project:** generate `reports/books_report.html` from the full books analysis

**Obsidian note:** `Data Engineering/05 - Report Generation/HTML Reports with Jinja2.md`

---

### Phase 8 — News Crawling & NewsAPI `[DONE]`
**Folder:** `lessons/08_news_api/`
- Crawl a real news site (e.g., VnExpress, BBC)
- Use NewsAPI (free tier) — structured JSON, no HTML parsing needed
- Extract: title, summary, source, published date
- Analyze: topic frequency, publication trends over time

**Obsidian notes:**
- `Data Engineering/06 - APIs/REST API Basics.md`
- `Data Engineering/06 - APIs/NewsAPI.md`

---

### Phase 9 — Social Media APIs `[DONE]`
**Folder:** `lessons/09_social_media/`

| Platform | Library / Method | Access | Cost |
|----------|-----------------|--------|------|
| Reddit | `praw` | Register app at reddit.com/prefs/apps | Free |
| YouTube | `google-api-python-client` | Google Cloud Console | Free quota |
| Threads | Threads API (Meta) | Meta Developer account + app review | Free |
| Twitter/X | Twitter API v2 | Developer account | $100+/month |
| Instagram/TikTok | No usable official API | — | — |

**Focus for learning:** Reddit (easiest) + YouTube (best trend data)
**Threads:** covered conceptually; requires Meta app approval before hands-on use

**Practice:** fetch top 100 Reddit posts from a subreddit → analyze trending topics → chart score vs. time

**Obsidian notes:**
- `Data Engineering/06 - APIs/Reddit API (PRAW).md`
- `Data Engineering/06 - APIs/YouTube Data API.md`
- `Data Engineering/06 - APIs/Threads API.md`

---

### Phase 10 — Jira API `[DONE]`
**Folder:** `lessons/10_jira_api/`
- Jira REST API authentication (API token)
- Fetch issues, sprints, statuses, assignees, dates
- Analyze: sprint velocity, bug trend, open vs. closed ratio

**Obsidian note:** `Data Engineering/06 - APIs/Jira REST API.md`

---

### Phase 11 — AI-Powered Analysis `[DONE]`
**Folder:** `lessons/11_advanced/`
- Use Claude API (`anthropic`) to summarize batches of articles/posts
- Extract: topics, sentiment, key entities
- Feed AI summaries into the report generator
- Build the final end-to-end pipeline

**Final project:** multi-source pipeline → crawl news + Reddit → AI summarize → HTML report with trends & predictions

**Obsidian notes:**
- `Data Engineering/07 - Advanced/AI Summarization with Claude API.md`
- `Data Engineering/Projects/News Crawler Project.md`

---

## Obsidian Vault Structure

```
📁 Data Engineering/
├── 📁 00 - Fundamentals/
│   ├── How the Web Works.md
│   ├── HTTP & HTML Basics.md          ← Phase 1 (done)
│   └── Python Libraries Overview.md
├── 📁 01 - Web Scraping/
│   ├── requests library.md
│   ├── BeautifulSoup.md
│   ├── CSS Selectors.md
│   ├── Handling Pagination.md
│   └── Crawling Etiquette & robots.txt.md
├── 📁 02 - Data Storage/
│   ├── JSON & CSV.md
│   └── SQLite basics.md
├── 📁 03 - Data Analysis/
│   ├── pandas.md
│   ├── Basic Statistics for Data Analysis.md
│   └── Trend Detection.md
├── 📁 04 - Visualization/
│   ├── matplotlib.md
│   └── plotly.md
├── 📁 05 - Report Generation/
│   ├── Markdown Reports.md
│   └── HTML Reports with Jinja2.md
├── 📁 06 - APIs/
│   ├── REST API Basics.md
│   ├── NewsAPI.md
│   ├── Reddit API (PRAW).md
│   ├── YouTube Data API.md
│   ├── Threads API.md
│   └── Jira REST API.md
├── 📁 07 - Advanced/
│   ├── Async Crawling with httpx.md
│   ├── JavaScript Sites with Playwright.md
│   └── AI Summarization with Claude API.md
└── 📁 Projects/
    ├── News Crawler Project.md
    └── Jira Analysis Project.md
```

---

## Milestones

| After Phase | You can... |
|---|---|
| 4 | Crawl any paginated website and save the data |
| 7 | Run a full pipeline: scrape → analyze → HTML report |
| 9 | Pull data from news + social media APIs |
| 11 | Build a professional multi-source report with AI summaries |

---

## Knowledge Base Workflow

After every session:
1. Run all scripts until they work
2. Copy the `OBSIDIAN_NOTE.md` from the lesson folder into your vault
3. Add `[[wikilinks]]` to connect related notes
