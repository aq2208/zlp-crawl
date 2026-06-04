# JSON & CSV (Data Storage)

> **Copy into vault:** `Data Engineering/02 - Data Storage/JSON & CSV.md`

---

## The Three Formats

| Format | Best for | Opens in |
|--------|----------|----------|
| JSON | Nested data, APIs, sharing between programs | Any text editor, browser |
| CSV | Flat/tabular data, analysis, sharing with non-programmers | Excel, Google Sheets, pandas |
| SQLite | Large datasets, incremental updates, SQL queries | DB Browser for SQLite, pandas |

---

## JSON

```python
import json

# Save
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(my_list, f, indent=2, ensure_ascii=False)

# Load
with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)
```

- `indent=2` → pretty-print (human readable)
- `ensure_ascii=False` → keeps £, é, ñ etc. intact

---

## CSV

```python
import csv

# Save
with open("data.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["title", "price", "rating"])
    writer.writeheader()
    writer.writerows(my_list)

# Load
with open("data.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    data = list(reader)
```

**Gotcha:** values loaded from CSV are always strings, even numbers. Use pandas to get proper types.

---

## SQLite

```python
import sqlite3

conn = sqlite3.connect("data.db")   # creates file if it doesn't exist
conn.row_factory = sqlite3.Row      # makes rows behave like dicts

# Create table
conn.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id     INTEGER PRIMARY KEY AUTOINCREMENT,
        title  TEXT,
        price  REAL,
        rating INTEGER
    )
""")

# Insert rows — always use ? placeholders, never f-strings (SQL injection risk)
conn.executemany(
    "INSERT INTO books (title, price, rating) VALUES (?, ?, ?)",
    [(b["title"], b["price"], b["rating"]) for b in books]
)
conn.commit()

# Query
cursor = conn.cursor()
cursor.execute("SELECT * FROM books ORDER BY price DESC LIMIT 5")
rows = cursor.fetchall()

conn.close()
```

---

## Key Takeaways

- Always open files with `encoding="utf-8"` to handle special characters
- CSV needs `newline=""` in the open() call (Windows line-ending quirk)
- SQLite uses `?` placeholders for values — never build SQL strings with f-strings
- Use `DROP TABLE IF EXISTS` before `CREATE TABLE` for a clean re-run during development

---

## When to pick which

```
Scraping 20 rows → JSON or CSV (doesn't matter)
Scraping 1000+ rows → SQLite
Sending data to an API → JSON
Opening in Excel → CSV
Querying with filters → SQLite
```

---

## Links

- [[BeautifulSoup]]
- [[pandas]]
- [[SQLite basics]]

## Practice code

`zlp-crawl/lessons/04_data_storage/`
