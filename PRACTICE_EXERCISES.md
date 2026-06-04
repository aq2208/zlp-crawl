# Practice Exercises

Do these after finishing each phase. Each exercise is designed to confirm you
understood the lesson — not just ran the code, but can write it yourself.

Difficulty: **[E]** Easy · **[M]** Medium · **[H]** Hard

---

## Phase 1 — HTML Basics

**[E] Exercise 1: Fetch and inspect**
Write a script from scratch (no copy-paste) that:
1. Downloads `http://books.toscrape.com`
2. Prints the page title (the `<title>` tag content)
3. Prints how many characters the raw HTML is

Expected output:
```
Title: All products | Books to Scrape - Sandbox
HTML length: 49128 characters
```

---

**[M] Exercise 2: Count tags**
Write a script that downloads `http://books.toscrape.com` and prints:
- How many `<a>` (link) tags are on the page
- How many `<img>` tags are on the page
- The `href` of the first link found

---

**[H] Exercise 3: Any website you use daily**
Pick any website you visit every day (a news site, a forum, anything public).
Download its HTML and answer: what is the tag that wraps each article headline?
Print all headline texts you find.

> Tip: Open DevTools → Elements → hover over headlines to find the tag.

---

## Phase 2 — Pagination & Polite Crawling

**[E] Exercise 1: Count pages**
Write a script that fetches pages 1, 2, and 3 of `books.toscrape.com` and prints
the URL and response status code for each. Use `time.sleep(0.5)` between requests.

---

**[M] Exercise 2: Find the last page**
The URL pattern is `http://books.toscrape.com/catalogue/page-{n}.html`.
Write a script that finds the last valid page number by fetching pages until you
get a 404 response. Print: `"Last page: {n}"`.

---

**[H] Exercise 3: robots.txt checker**
Write a function `is_allowed(url)` that:
1. Extracts the domain from the URL
2. Fetches `domain/robots.txt`
3. Returns `True` if `User-agent: *` has no `Disallow` rule for that path,
   `False` otherwise

Test it on two URLs: one that is allowed, one that is not.

---

## Phase 3 — HTML Parsing with BeautifulSoup

**[E] Exercise 1: Single book details**
Write a script that fetches `http://books.toscrape.com` and for the **first book
only** prints:
- Title
- Price
- Whether it is In Stock or not

---

**[M] Exercise 2: Links extractor**
Write a script that fetches any webpage and prints all unique external links
(links that start with `http`). Remove duplicates. Sort alphabetically.

---

**[M] Exercise 3: Books under £10**
Write a script that scrapes page 1 of `books.toscrape.com` and prints only the
books priced under £10.00, sorted cheapest first.

---

**[H] Exercise 4: Build a scraper for a new site**
Scrape `https://quotes.toscrape.com` (a practice site like books). For each quote
on page 1, extract:
- The quote text
- The author name
- The tags (list of tag words)

Print them in a readable format. No hints on which tags to use — inspect the page
yourself with DevTools.

---

## Phase 4 — Data Storage

**[E] Exercise 1: JSON round-trip**
Write a script that:
1. Creates a list of 3 dicts (any data you want — movies, games, foods)
2. Saves it to `output.json`
3. Reads it back from the file
4. Prints each item

---

**[M] Exercise 2: CSV with headers**
Scrape 5 books from `books.toscrape.com` (just page 1, first 5 results) and save
them to `my_books.csv` with columns: `title`, `price`, `rating`, `in_stock`.
Open the file in Excel/Numbers to verify it looks correct.

---

**[M] Exercise 3: SQLite query**
Save 20 books to a SQLite database. Then write a second script that reads from the
database and answers these questions using SQL queries:
- How many books are in stock?
- What is the most expensive book?
- How many books have a rating of 4 or 5?

---

**[H] Exercise 4: Append without duplicates**
Write a script that scrapes books and saves them to SQLite, but if you run the
script twice, it should not create duplicate rows. Each book should only be
inserted once. Hint: use `INSERT OR IGNORE` with a `UNIQUE` constraint on title.

---

## Phase 5 — pandas

**[E] Exercise 1: Basic exploration**
Load `reports/books_all.csv` (or scrape page 1 if it doesn't exist) into a
DataFrame and answer using pandas — no manual counting:
- How many books are there?
- What is the average price?
- What is the most common rating?

---

**[M] Exercise 2: Category analysis**
Using the books DataFrame, find:
- The category with the most books
- The category with the highest average price
- The top 3 cheapest categories (by average price)

Print the results as a formatted table.

---

**[M] Exercise 3: Filter and rank**
Create a "value score" column: `value = rating / price` (high rating, low price =
good value). Print the top 10 books sorted by value score descending.

---

**[H] Exercise 4: Data from scratch**
Without using the books dataset, create a DataFrame manually from a list of dicts
(invent 10 rows of any data). Then:
- Add a new calculated column
- Filter rows based on a condition
- Group by a column and get the count per group
- Export to CSV

This tests whether you understand pandas concepts vs just following the book examples.

---

## Phase 6 — Visualization

**[E] Exercise 1: Your first chart**
Write a script from scratch that creates a bar chart of the top 5 book categories
by count. Save it to `reports/top_categories.png`.

---

**[M] Exercise 2: Two charts, one figure**
Create a figure with 2 subplots side by side:
- Left: bar chart of average price per rating (1–5 stars)
- Right: histogram of all book prices

Save to `reports/price_analysis.png`.

---

**[M] Exercise 3: Interactive chart**
Using plotly, create a scatter plot where:
- X axis = price
- Y axis = rating
- Hover tooltip shows the book title
- Color = rating (so 5-star books are a different color than 1-star)

Save as `reports/scatter.html` and open it in your browser.

---

**[H] Exercise 4: Chart inside HTML**
Write a script that:
1. Creates a matplotlib chart
2. Encodes it as base64
3. Writes an HTML file that shows the chart inline (no external image files)

The HTML file should be self-contained — moving it to another folder should still
display the chart correctly.

---

## Phase 7 — Report Generation

**[E] Exercise 1: Markdown report**
Write a script that generates a Markdown file `reports/my_report.md` containing:
- A heading with today's date
- A table of the top 10 most expensive books
- A bullet list of the top 3 categories

---

**[M] Exercise 2: Jinja2 template**
Create a Jinja2 template string (in Python, no external file needed) that renders
an HTML table from a list of dicts. Test it with 5 rows of made-up data. Print
the rendered HTML to the terminal.

---

**[H] Exercise 3: Full report from scratch**
Without looking at the lesson scripts, write a script that:
1. Scrapes page 1 of books.toscrape.com
2. Analyzes the data (min/max price, most common rating)
3. Creates one chart
4. Generates an HTML report with the stats + embedded chart

This is the full Phase 1–7 pipeline in one script you wrote yourself.

---

## Phase 8 — News Crawling

**[E] Exercise 1: RSS reader**
Write a script that fetches the BBC News RSS feed and prints the title and
publication date of each article. Just the text — no analysis yet.

> BBC RSS: `http://feeds.bbci.co.uk/news/rss.xml`

---

**[M] Exercise 2: Hacker News top stories**
Scrape the front page of `https://news.ycombinator.com` and print:
- The rank (1, 2, 3...)
- The title
- The points (score)
- The number of comments

Sort by points descending.

---

**[H] Exercise 3: Compare two sources**
Fetch headlines from both Hacker News and BBC RSS. Find words that appear in
headlines on both sources (ignore common words like "the", "a", "in"). Print the
overlapping words — these are topics both tech and mainstream media are covering.

---

## Phase 9 — Social Media APIs

> These exercises require API credentials in `config.py`.

**[E] Exercise 1: Reddit hot posts**
Fetch the top 10 posts from `r/python` (or any subreddit you like). Print:
- Title
- Score (upvotes)
- Number of comments
- URL

---

**[M] Exercise 2: Subreddit trend**
Pick a subreddit related to your work or interests. Fetch the top 25 posts and
answer:
- What is the average score?
- What is the most common word in post titles? (exclude short words)
- What percentage of posts have more than 100 comments?

---

**[M] Exercise 3: YouTube channel stats**
Pick any YouTube channel (get its channel ID from the URL). Use the YouTube API
to fetch its 10 most recent videos and print: title, view count, like count,
publish date. Sort by view count descending.

---

## Phase 10 — Jira API

> These exercises require a real Jira instance and credentials in `config.py`.

**[E] Exercise 1: Count by status**
Write a JQL query to fetch all tickets in your project. Count how many are in each
status (To Do, In Progress, Done, etc.) and print a summary table.

---

**[M] Exercise 2: Stale tickets**
Find all tickets that have been "In Progress" for more than 7 days without any
update. Print the ticket key, title, assignee, and how many days it has been stale.

---

**[H] Exercise 3: Assignee workload**
Fetch all open tickets (status != Done). Group by assignee. For each assignee,
show: number of open tickets, breakdown by priority (High/Medium/Low). Generate a
CSV report from this data.

---

## Phase 11 — AI-Powered Analysis

> These exercises require `ANTHROPIC_API_KEY` in `config.py`.
> Cost per exercise: less than $0.01.

**[E] Exercise 1: Summarize anything**
Pick any 3 articles from a news site you read. Copy-paste their first paragraph
into a Python list. Send all 3 to Claude and ask for a 2-sentence summary of each.
Print the summaries.

---

**[M] Exercise 2: Sentiment pipeline**
Scrape 10 headlines from Hacker News. Send them to Claude and ask it to label each
headline as `positive`, `neutral`, or `negative`. Return the result as JSON.
Print a count: how many of today's HN headlines are positive vs negative?

---

**[M] Exercise 3: Entity extraction**
Take 5 news articles and ask Claude to extract all company names and person names
mentioned in each. Return as JSON. Then count: which company appears most across
all articles?

---

**[H] Exercise 4: Build your own pipeline**
Without looking at `05_mini_project.py`, write a complete pipeline that:
1. Fetches news from any source (HN scrape, RSS, or NewsAPI)
2. Sends headlines to Claude for trend analysis
3. Generates an HTML report with the trends

This is the full capstone you can show to someone as a working project.

---

## Capstone Challenge

After completing all 11 phases, build this from scratch — no looking at lesson
scripts:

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
