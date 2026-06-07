# How to Learn This Curriculum

This document is your learning roadmap. Every phase has sample code ready to run,
an Obsidian note to copy into your knowledge base, and a clear checklist of what
you should understand by the end.

---

## Companion Files

| File | Purpose |
|------|---------|
| `HOW_TO_LEARN.md` | This file — what to read, run, and understand per phase |
| `PRACTICE_EXERCISES.md` | Exercises to do after each phase to confirm understanding |
| `config.py` | Fill in your API keys here — the only file you ever need to edit |
| `CURRICULUM.md` | Full course overview and phase status |

---

## Setup (Do This First)

```bash
pip install -r requirements.txt
```

You do not need any API keys to start. Phases 1–7 work entirely offline or with
free public websites. Phases 8–11 have fallback mock data so you can still run
every script even without keys.

When you are ready to use real APIs, open `config.py` and fill in your credentials.
That is the only file you ever need to edit.

---

## Learning Order

**Go through the phases in order: 1 → 2 → 3 → ... → 11. Do not skip.**

Each phase depends on the previous one:
- Phase 3 (BeautifulSoup) assumes you can already fetch a page (Phase 1–2)
- Phase 5 (pandas) assumes you have data saved to CSV (Phase 4)
- Phase 7 (reports) assumes you can generate charts (Phase 6)
- Phase 11 (AI analysis) assumes you can scrape news and generate HTML (Phases 8, 7)

If you skip ahead, the code will still run (it has fallbacks), but you will not
understand where the data comes from or why the code is written the way it is.
The understanding is more important than the output.

---

## How Each Phase Works

Every phase follows the same pattern — in this exact order:

1. **Run the script first** — `python3 lessons/XX/NN_script.py`. See the output before
   reading the code. This gives you a mental picture of what the code is supposed to do.
2. **Read the code** — now go through the `.py` file line by line. Every script is
   heavily commented to explain the why, not just the what. The output you just saw
   makes the code easier to follow.
3. **Modify and re-run** — change one small thing (a number, a URL, a filter) and
   re-run. See what breaks or changes. This is where real understanding forms.
4. **Do the exercises** — write code from scratch without copying the lesson scripts.
   This is the real test of whether you understood or just watched.
5. **Copy the Obsidian note last** — open `OBSIDIAN_NOTE.md` and paste it into your
   vault. The note is a summary of what you just learned, not a way to learn it.
   It means more — and sticks better — after you have done the work.

---

## Phase 1 — HTML Basics
**Folder:** `lessons/01_html_basics/`
**Requires API key:** No

### Scripts to run (in order)
| File | What it does |
|------|-------------|
| `01_what_is_html.py` | Downloads a real webpage, prints the raw HTML |
| `02_html_structure.py` | Explains tags, attributes, nesting visually |
| `03_finding_elements.py` | Finds `<h1>`, `<p>`, `<a>` tags in downloaded HTML |

### How to practice
- Change the URL in `01_what_is_html.py` to any website you visit daily.
- Open DevTools in your browser (F12 → Elements tab) while the script runs. Compare
  what you see in the browser to what the script downloads.
- Try finding a different tag in `03_finding_elements.py` (e.g., `find("title")`).

### What you should understand after this phase
- What HTTP is: your browser sends a request, the server sends HTML back
- The difference between HTML structure (tags, tree) and what you see visually
- Why `response.encoding = "utf-8"` matters (special characters like £, é)
- `response.text` gives you the raw HTML string

### Exercises
**[E] Fetch and inspect** — Write a script from scratch (no copy-paste) that downloads `http://books.toscrape.com`, prints the page `<title>` tag content, and prints how many characters the raw HTML is.

**[M] Count tags** — Download `http://books.toscrape.com` and print: how many `<a>` tags, how many `<img>` tags, and the `href` of the first link found.

**[H] Any site you use daily** — Pick any website you visit every day. Download its HTML and find the tag that wraps each headline or article title. Print all of them. Hint: use DevTools to inspect first.

---

## Phase 2 — Pagination & Polite Crawling
**Folder:** `lessons/02_requests/`
**Requires API key:** No

### Scripts to run (in order)
| File | What it does |
|------|-------------|
| `01_pagination_basics.py` | Shows how URL page numbers work, fetches page 1 and 2 |
| `02_polite_crawling.py` | Adds delays and User-Agent headers |
| `03_robots_txt.py` | Reads and explains `robots.txt` rules |
| `04_mini_project.py` | Crawls all 50 pages of books.toscrape.com |

### How to practice
- Run `04_mini_project.py` and watch it crawl page by page. Change `time.sleep(0.5)`
  to `0.1` and see how much faster it goes (but less polite).
- Visit `http://books.toscrape.com/robots.txt` in your browser manually. Then run
  `03_robots_txt.py` and compare.

### What you should understand after this phase
- URL patterns: how `page-1.html`, `page-2.html` lets you iterate through pages
- Why you add `time.sleep()`: server rate limits, being a respectful crawler
- What `User-Agent` is: you tell the server who you are
- What `robots.txt` is: the server's rules for what crawlers may access

### Exercises
**[E] Count pages** — Write a script that fetches pages 1, 2, and 3 of `books.toscrape.com` and prints the URL and HTTP status code for each. Use `time.sleep(0.5)` between requests.

**[M] Find the last page** — The URL pattern is `http://books.toscrape.com/catalogue/page-{n}.html`. Write a script that finds the last valid page number by fetching pages until you get a 404. Print: `"Last page: {n}"`.

**[H] robots.txt checker** — Write a function `is_allowed(url)` that fetches the site's `robots.txt`, checks whether `User-agent: *` has a `Disallow` rule for that path, and returns `True` or `False`. Test it on two URLs.

---

## Phase 3 — HTML Parsing with BeautifulSoup
**Folder:** `lessons/03_beautifulsoup/`
**Requires API key:** No

### Scripts to run (in order)
| File | What it does |
|------|-------------|
| `01_one_book.py` | Extracts title, price, rating from a single book |
| `02_all_books.py` | Loops over all books on one page |
| `03_clean_data.py` | Cleans price strings, converts ratings to numbers |
| `04_mini_project.py` | Full scraper: extracts + cleans + prints a table |

### How to practice
- In `01_one_book.py`, use your browser's DevTools (right-click → Inspect) to find
  a different HTML element and write a `find()` call for it.
- Try using a CSS selector: `soup.select("article.product_pod")` instead of
  `soup.find_all("article")`.

### What you should understand after this phase
- `BeautifulSoup(html, "html.parser")` — turns a string into a navigable tree
- `find()` returns the first match; `find_all()` returns a list
- CSS selectors: `.class-name`, `#id`, `tag.class`
- `.get_text(strip=True)` vs `.text` — always use `strip=True` to remove whitespace
- Data cleaning: `price.replace("£", "").strip()`, `float(...)` to convert strings

### Exercises
**[E] Single book details** — Write a script that fetches `http://books.toscrape.com` and for the first book only prints: title, price, and whether it is In Stock or not.

**[M] Books under £10** — Scrape page 1 of `books.toscrape.com` and print only books priced under £10.00, sorted cheapest first.

**[M] Links extractor** — Fetch any webpage and print all unique external links (starting with `http`). Remove duplicates and sort alphabetically.

**[H] New site from scratch** — Scrape `https://quotes.toscrape.com`. For each quote on page 1, extract the quote text, author name, and tags. No hints on which HTML tags to use — inspect the page yourself with DevTools.

---

## Phase 4 — Data Storage
**Folder:** `lessons/04_data_storage/`
**Requires API key:** No

### Scripts to run (in order)
| File | What it does |
|------|-------------|
| `01_save_json.py` | Saves scraped books to `books.json` |
| `02_save_csv.py` | Saves to `books.csv` (opens in Excel) |
| `03_save_sqlite.py` | Saves to `books.db` (SQLite database) |
| `04_mini_project.py` | Scrapes + saves to all three formats |

### How to practice
- After running `02_save_csv.py`, open `reports/books.csv` in Excel or Numbers.
- After running `03_save_sqlite.py`, install the VS Code extension "SQLite Viewer"
  and browse `books.db` visually.
- Modify `03_save_sqlite.py` to add a new column like `scraped_at` with today's date.

### What you should understand after this phase
- JSON: best for nested/complex data, readable in any text editor
- CSV: best for flat tabular data, compatible with Excel
- SQLite: best for large datasets you need to query/filter later
- Why you NEVER use f-strings in SQL: `INSERT INTO t VALUES ('{name}')` is a
  security vulnerability. Always use `?` placeholders.

### Exercises
**[E] JSON round-trip** — Write a script that creates a list of 3 dicts (any data you want), saves it to `output.json`, reads it back, and prints each item.

**[M] CSV with headers** — Scrape the first 5 books from `books.toscrape.com` and save to `my_books.csv` with columns: `title`, `price`, `rating`, `in_stock`. Open in Excel to verify.

**[M] SQLite queries** — Save 20 books to a SQLite database. Then write a second script that reads from the database and answers: How many books are in stock? What is the most expensive book? How many have a rating of 4 or 5?

**[H] Append without duplicates** — Write a scraper that saves books to SQLite, but if you run the script twice it should not create duplicate rows. Hint: use `INSERT OR IGNORE` with a `UNIQUE` constraint on title.

---

## Phase 5 — Data Analysis with pandas
**Folder:** `lessons/05_pandas/`
**Requires API key:** No
**Note:** If `reports/books_all.csv` doesn't exist yet, scripts scrape page 1 live.

### Scripts to run (in order)
| File | What it does |
|------|-------------|
| `01_load_dataframe.py` | Loads CSV into a DataFrame, prints shape and columns |
| `02_filter_sort.py` | Filters rows, sorts by price and rating |
| `03_groupby.py` | Groups by category, calculates averages per group |
| `04_stats.py` | `describe()`, mean, median, correlation |
| `05_mini_project.py` | Full analysis: top categories, price distribution, insights |

### How to practice
- After running `01_load_dataframe.py`, open a Python REPL (`python3`) and type
  `import pandas as pd; df = pd.read_csv("reports/books_all.csv")`. Explore with
  `df.head()`, `df.columns`, `df["price"].max()`.
- In `02_filter_sort.py`, change the price threshold from 20 to 30 and re-run.

### What you should understand after this phase
- A DataFrame is a table: rows are records, columns are fields
- `df[df["price"] > 20]` — boolean indexing (filtering rows)
- `df.sort_values("price", ascending=False)` — sorting
- `df.groupby("category")["price"].mean()` — aggregating by group
- `df.describe()` — instant summary statistics (count, mean, std, min, max)

### Exercises
**[E] Basic exploration** — Load the books CSV into a DataFrame and answer using pandas (no manual counting): How many books are there? What is the average price? What is the most common rating?

**[M] Category analysis** — Find: the category with the most books, the category with the highest average price, and the top 3 cheapest categories by average price. Print as a formatted table.

**[M] Value score** — Create a new column: `value = rating / price` (high rating + low price = good deal). Print the top 10 books sorted by value score descending.

**[H] Data from scratch** — Create a DataFrame manually from a list of 10 dicts (invent the data). Add a calculated column, filter rows, group by a column, and export to CSV. This tests whether you understand pandas or just followed examples.

---

## Phase 6 — Visualization
**Folder:** `lessons/06_visualization/`
**Requires API key:** No

### Scripts to run (in order)
| File | What it does |
|------|-------------|
| `01_matplotlib_basics.py` | Bar chart and line chart from book data |
| `02_matplotlib_subplots.py` | Multiple charts in one figure side by side |
| `03_plotly_basics.py` | Interactive charts (open in browser) |
| `04_base64_embed.py` | Encodes a chart as base64 for embedding in HTML |
| `05_mini_project.py` | Full dashboard: 4 charts saved as PNG + HTML |

### How to practice
- In `01_matplotlib_basics.py`, change `color="steelblue"` to `color="coral"`.
- In `03_plotly_basics.py`, change `hover_data` to include more columns.
- Open `reports/books_dashboard.html` in Chrome — hover over the plotly charts.

### What you should understand after this phase
- `plt.savefig()` saves to disk; never use `plt.show()` in automated scripts
- `plt.close()` after every save — prevents charts from bleeding into each other
- plotly charts are interactive HTML; matplotlib charts are static images
- base64 encoding lets you embed an image directly inside HTML without a separate file

### Exercises
**[E] Your first chart** — Write a script from scratch that creates a bar chart of the top 5 book categories by count. Save it to `reports/top_categories.png`.

**[M] Two charts, one figure** — Create a figure with 2 subplots side by side: left = bar chart of average price per rating (1–5 stars), right = histogram of all book prices. Save to `reports/price_analysis.png`.

**[M] Interactive scatter** — Using plotly, create a scatter plot: X = price, Y = rating, hover tooltip shows the book title, color = rating. Save as `reports/scatter.html`.

**[H] Chart inside HTML** — Write a script that creates a matplotlib chart, encodes it as base64, and writes a self-contained HTML file that displays the chart inline. Moving the HTML file to another folder should still show the chart.

---

## Phase 7 — Report Generation
**Folder:** `lessons/07_report_generation/`
**Requires API key:** No
**Output:** `reports/books_report.html` and `reports/books_full_report.html`

### Scripts to run (in order)
| File | What it does |
|------|-------------|
| `01_markdown_report.py` | Generates a `.md` report from scraped data |
| `02_jinja2_basics.py` | Teaches Jinja2 templates: `{{ }}`, `{% for %}`, `{% if %}` |
| `03_html_report.py` | Generates a styled HTML report with Jinja2 |
| `04_mini_project.py` | Full pipeline: scrape → analyze → visualize → HTML report |

### How to practice
- Open `reports/books_full_report.html` in Chrome. This is the end product of
  Phases 1–7 combined.
- In `02_jinja2_basics.py`, add a new field to the template and pass a value for it.
- In `04_mini_project.py`, change the CSS colors in the template to match your style.

### What you should understand after this phase
- Jinja2 separates data (Python) from presentation (HTML template)
- `{{ variable }}` prints a value; `{% for item in list %}` loops; `{% if %}` branches
- `template.render(data=data)` injects your Python data into the HTML
- A self-contained HTML report embeds all charts as base64 — no external files needed

### Exercises
**[E] Markdown report** — Write a script that generates `reports/my_report.md` containing: a heading with today's date, a table of the top 10 most expensive books, and a bullet list of the top 3 categories.

**[M] Jinja2 template** — Create a Jinja2 template string in Python that renders an HTML table from a list of dicts. Test it with 5 rows of made-up data. Print the rendered HTML.

**[H] Full report from scratch** — Without looking at any lesson script, write a script that: scrapes page 1, analyzes the data (min/max price, most common rating), creates one chart, and generates an HTML report with the stats + embedded chart. This is the full Phase 1–7 pipeline in one script you wrote yourself.

---

## Phase 8 — News Crawling & NewsAPI
**Folder:** `lessons/08_news_api/`
**Requires API key:** Scripts 03, 04, 05 need `NEWS_API_KEY` in `config.py`
**Free scripts (no key):** `01_scrape_hn.py`, `02_scrape_rss.py`

### Scripts to run (in order)
| File | Needs key? | What it does |
|------|-----------|-------------|
| `01_scrape_hn.py` | No | Scrapes Hacker News front page live |
| `02_scrape_rss.py` | No | Parses BBC News RSS feed (XML) |
| `03_newsapi_intro.py` | Yes | Fetches articles from NewsAPI |
| `04_newsapi_analysis.py` | Yes | Analyzes article trends over time |
| `05_mini_project.py` | No (mock fallback) | HN + BBC combined → saves to JSON |

### How to get NewsAPI key (free tier: 100 requests/day)
1. Go to `https://newsapi.org/` → Sign up
2. Copy your API key
3. Paste it into `config.py`: `NEWS_API_KEY = "your-key-here"`

### What you should understand after this phase
- HTML scraping works on any page but breaks when the site redesigns
- RSS feeds are stable, structured XML — prefer them when available
- APIs (like NewsAPI) are the most reliable: structured JSON, versioned, documented
- The difference: scraping = reading the public webpage; API = the site gives you data

### Exercises
**[E] RSS reader** — Write a script that fetches the BBC News RSS feed (`http://feeds.bbci.co.uk/news/rss.xml`) and prints the title and publication date of each article.

**[M] Hacker News top stories** — Scrape `https://news.ycombinator.com` and print each story's rank, title, score (points), and comment count. Sort by score descending.

**[H] Compare two sources** — Fetch headlines from both Hacker News and BBC RSS. Find words that appear in headlines on both sources (ignore words like "the", "a", "in"). Print the overlapping words — these are topics both tech and mainstream media are covering today.

---

## Phase 9 — Social Media APIs
**Folder:** `lessons/09_social_media/`
**Requires API key:** All scripts need credentials in `config.py`

### Scripts to run (in order)
| File | Platform | What it does |
|------|---------|-------------|
| `00_overview.py` | All | Comparison of all platforms, costs, access levels |
| `01_reddit_setup.py` | Reddit | Tests credentials, fetches sample posts |
| `02_reddit_analysis.py` | Reddit | Top posts, comment counts, trend analysis |
| `03_youtube_setup.py` | YouTube | Channel stats, video trends |
| `04_threads_intro.py` | Threads | Own profile posts and insights |

### How to get credentials

**Reddit (free, no credit card):**
1. Go to `https://www.reddit.com/prefs/apps` → Create App → Script
2. Set `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT` in `config.py`

**YouTube (free, 10,000 units/day):**
1. Go to Google Cloud Console → Enable YouTube Data API v3 → Create API Key
2. Set `YOUTUBE_API_KEY` in `config.py`

**Threads (requires Meta Developer account):**
1. `https://developers.facebook.com/` → Create App → Add Threads API product
2. Set `THREADS_ACCESS_TOKEN` and `THREADS_USER_ID` in `config.py`

### What you should understand after this phase
- OAuth2 vs API Key: Reddit/YouTube use API keys; Threads uses user tokens
- Rate limits: every platform has a quota — you must track how many calls you make
- `praw` (Python Reddit API Wrapper) handles Reddit's OAuth automatically
- You can only read your own Threads data — not other users' (by design)
- Twitter/X is not free ($100+/month) — it is excluded from this curriculum

### Exercises
**[E] Reddit hot posts** — Fetch the top 10 posts from `r/python` (or any subreddit you like). Print: title, score, number of comments, URL.

**[M] Subreddit trend** — Pick a subreddit related to your interests. Fetch the top 25 posts and answer: What is the average score? What is the most common word in post titles (excluding short words)? What percentage of posts have more than 100 comments?

**[M] YouTube channel stats** — Pick any YouTube channel. Use the API to fetch its 10 most recent videos and print: title, view count, like count, publish date. Sort by view count descending.

---

## Phase 10 — Jira API
**Folder:** `lessons/10_jira_api/`
**Requires API key:** Yes — `JIRA_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` in `config.py`

### Scripts to run (in order)
| File | What it does |
|------|-------------|
| `01_jira_setup.py` | Tests connection, verifies credentials |
| `02_fetch_issues.py` | Fetches tickets with JQL queries |
| `03_analyze_issues.py` | Groups by status, assignee, sprint velocity |
| `04_mini_project.py` | Full Jira analysis → CSV + HTML report |

### How to get credentials
1. Log in to your Jira (`yourcompany.atlassian.net`)
2. Go to `https://id.atlassian.com/manage-profile/security/api-tokens` → Create token
3. Set `JIRA_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` in `config.py`

### What you should understand after this phase
- JQL (Jira Query Language): `project = DEV AND status = "In Progress" ORDER BY created DESC`
- Basic auth with base64: `base64(email:token)` sent as `Authorization` header
- Pagination in REST APIs: `startAt=0&maxResults=50` parameters
- Turning ticket data into business insights: velocity, bottlenecks, bug trends

### Exercises
**[E] Count by status** — Fetch all tickets in your Jira project. Count how many are in each status and print a summary table.

**[M] Stale tickets** — Find all tickets that have been "In Progress" for more than 7 days without any update. Print: ticket key, title, assignee, and how many days it has been stale.

**[H] Assignee workload** — Fetch all open tickets. Group by assignee. For each assignee show: number of open tickets, breakdown by priority (High/Medium/Low). Export to CSV.

---

## Phase 11 — AI-Powered Analysis with Claude
**Folder:** `lessons/11_advanced/`
**Requires API key:** `ANTHROPIC_API_KEY` in `config.py`
**Free fallback:** All scripts show mock output if key is missing

### Scripts to run (in order)
| File | What it does |
|------|-------------|
| `01_claude_api_intro.py` | First API call: ask Claude a question, see the response |
| `02_summarize_articles.py` | Feed 10 articles, get a 3-bullet summary |
| `03_extract_insights.py` | Get structured JSON (topic, sentiment, entities) per article |
| `04_trend_detection.py` | Feed 20 headlines, Claude returns top 3 macro-trends |
| `05_mini_project.py` | Full pipeline: HN scrape + BBC RSS → Claude → Jinja2 HTML report |

### How to get credentials
1. Go to `https://console.anthropic.com/` → Sign up → API Keys → Create Key
2. Set `ANTHROPIC_API_KEY` in `config.py`
3. Cost: `claude-haiku-4-5` is very cheap (~$0.001 per run for these scripts)

### What you should understand after this phase
- The Claude API is stateless: you send messages, it responds, no memory between calls
- Prompt engineering: "Return ONLY valid JSON" prevents preamble that breaks `json.loads()`
- Ask for structured output: define the exact JSON schema in the prompt
- `supporting_headlines` pattern: make Claude cite evidence to reduce hallucination
- `max_tokens` controls cost and response length

### Exercises
**[E] Summarize anything** — Pick any 3 articles from a news site. Copy-paste the first paragraph of each into a Python list. Send all 3 to Claude and ask for a 2-sentence summary of each. Print the summaries.

**[M] Sentiment pipeline** — Scrape 10 headlines from Hacker News. Send them to Claude and ask it to label each as `positive`, `neutral`, or `negative` — return as JSON. Print the count: how many of today's HN headlines are positive vs negative?

**[M] Entity extraction** — Take 5 news articles and ask Claude to extract all company names and person names from each — return as JSON. Count which company appears most across all articles.

**[H] Build your own pipeline** — Without looking at `05_mini_project.py`, write a complete pipeline: fetch news from any source, send to Claude for trend analysis, generate an HTML report with the results. This is the full capstone you can show to someone as a working project.

---

## The Full Pipeline (Capstone)

After completing all 11 phases, you can run the capstone:

```bash
python3 lessons/11_advanced/05_mini_project.py
```

This runs the full pipeline in one script:
1. Scrapes Hacker News for live tech stories
2. Fetches BBC News via RSS
3. Sends all headlines to Claude for trend analysis
4. Generates a styled HTML report with `reports/ai_report.html`

Open `reports/ai_report.html` in your browser — that is the client-facing output
you set out to build.

---

## Obsidian Knowledge Base

Each phase has an `OBSIDIAN_NOTE.md` file. Copy its contents into your vault:

```
📁 Data Engineering/
├── 📁 01 - Web Scraping/   ← paste from lessons/01-04 OBSIDIAN_NOTE.md
├── 📁 02 - Data Analysis/  ← paste from lessons/05-06 OBSIDIAN_NOTE.md
├── 📁 03 - Reports/        ← paste from lessons/07 OBSIDIAN_NOTE.md
├── 📁 04 - APIs/           ← paste from lessons/08-10 OBSIDIAN_NOTE.md
└── 📁 05 - Advanced/       ← paste from lessons/11 OBSIDIAN_NOTE.md
```

After copying, use Obsidian's Graph View to see how concepts connect. The notes
use `[[wikilinks]]` so they automatically form a knowledge graph.

---

## Capstone Challenge

After completing all 11 phases, build this from scratch — no looking at lesson scripts:

**"Weekly Tech Briefing Generator"**

1. Scrape Hacker News top 20 stories
2. Fetch BBC Tech RSS feed
3. Send all headlines to Claude: ask for top 3 trends + one-line summary per trend
4. Generate an HTML report containing:
   - Date and time of generation
   - Top 3 trends with confidence level
   - Full list of sources used
   - A bar chart showing headline count per source
5. Save to `reports/weekly_briefing.html`

If you can build this without help, you have completed the entire curriculum.

---

## Progress Checklist

- [ ] Phase 1 — Can explain what HTML is and download a webpage with Python
- [ ] Phase 2 — Can crawl multiple pages with polite delays
- [ ] Phase 3 — Can extract specific data from any HTML page with BeautifulSoup
- [ ] Phase 4 — Can save scraped data to JSON, CSV, and SQLite
- [ ] Phase 5 — Can load data into pandas and answer questions about it
- [ ] Phase 6 — Can generate bar charts, line charts, and interactive plots
- [ ] Phase 7 — Can produce a styled HTML report from data + charts
- [ ] Phase 8 — Can fetch news from RSS feeds and the NewsAPI
- [ ] Phase 9 — Can fetch posts from Reddit and YouTube via their APIs
- [ ] Phase 10 — Can query Jira tickets and analyze sprint data
- [ ] Phase 11 — Can use Claude to summarize, extract JSON, and detect trends

When all boxes are checked, you have the full pipeline: **crawl → store → analyze
→ visualize → report → AI-enhance**.
