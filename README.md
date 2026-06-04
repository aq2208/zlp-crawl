# python-data-crawling

A complete Python course for web crawling, scraping, data analysis, and report generation — from beginner to a working AI-powered data pipeline.

## What you'll build

By the end of this course you will have a pipeline that:
1. Crawls data from websites, news feeds, social media (Reddit, YouTube, Threads), and Jira
2. Stores it in JSON, CSV, or SQLite
3. Analyzes it with pandas
4. Visualizes it with matplotlib and plotly
5. Generates styled HTML reports with Jinja2
6. Uses the Claude AI API to summarize, extract insights, and detect trends

## How to start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Read `HOW_TO_LEARN.md` — your complete learning roadmap with scripts, exercises, and concept checklists for all 11 phases.

3. Start with Phase 1 — no API keys needed for the first 7 phases:
   ```bash
   python3 lessons/01_html_basics/01_what_is_html.py
   ```

4. When you reach Phases 8–11, fill in your API credentials in `config.py`.

## Course structure

| Phase | Topic | API key needed |
|-------|-------|---------------|
| 1 | HTML Basics | No |
| 2 | Pagination & Polite Crawling | No |
| 3 | HTML Parsing with BeautifulSoup | No |
| 4 | Data Storage (JSON, CSV, SQLite) | No |
| 5 | Data Analysis with pandas | No |
| 6 | Visualization (matplotlib, plotly) | No |
| 7 | Report Generation with Jinja2 | No |
| 8 | News Crawling & NewsAPI | Optional |
| 9 | Social Media APIs (Reddit, YouTube, Threads) | Yes |
| 10 | Jira API | Yes |
| 11 | AI Analysis with Claude | Yes |

## Files

| File | Purpose |
|------|---------|
| `HOW_TO_LEARN.md` | Learning roadmap — what to run, read, and understand per phase |
| `PRACTICE_EXERCISES.md` | Standalone exercise reference (also embedded in HOW_TO_LEARN) |
| `config.py` | All API credentials in one place — only file you need to edit |
| `CURRICULUM.md` | Full course overview and phase status |
| `lessons/` | All lesson scripts, one folder per phase |
| `reports/` | Generated output files (CSV, HTML, charts) |
