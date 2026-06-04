---
vault_path: "Data Engineering/03 - Data Analysis/pandas.md"
tags: [pandas, data-analysis, python, dataframe]
phase: 5
---

# pandas — Data Analysis in Python

## What is pandas?

pandas is Python's standard library for working with **tabular data** (rows and columns). Think of it as Excel in Python — programmable, fast, and capable of handling millions of rows.

```python
import pandas as pd

# Create a DataFrame from a list of dicts (same structure as your scraped data)
books = [{"title": "Dune", "price": 12.99, "rating": 5}]
df = pd.DataFrame(books)
```

## Creating a DataFrame

```python
# From a list of dicts (most common in web scraping)
df = pd.DataFrame(list_of_dicts)

# From a CSV file
df = pd.read_csv("reports/books.csv")

# From a SQLite database
import sqlite3
conn = sqlite3.connect("reports/books.db")
df = pd.read_sql("SELECT * FROM books", conn)
conn.close()
```

## Essential Exploration Commands

```python
df.shape          # (rows, columns) tuple — always check this first
df.dtypes         # data type of each column (pandas auto-infers these)
df.head()         # first 5 rows
df.head(10)       # first 10 rows
df.tail()         # last 5 rows
df.describe()     # summary statistics for numeric columns
df.info()         # column names, types, and null counts
df.columns        # list of column names
```

## Filtering Rows

Filtering uses a **boolean condition** inside `[]`:

```python
# Single condition
expensive = df[df["price"] > 40]

# Multiple conditions — use & (AND) or | (OR), always wrap in ()
mid_range = df[(df["price"] >= 20) & (df["price"] <= 40)]
high_or_cheap = df[(df["price"] > 50) | (df["price"] < 15)]

# Filter by exact value
five_star = df[df["rating"] == 5]
```

## Sorting

```python
# Sort by one column (ascending by default)
df.sort_values("price")

# Sort descending
df.sort_values("price", ascending=False)

# Sort by multiple columns
df.sort_values(by=["rating", "price"], ascending=[False, True])
#               rating high→low, price low→high (tie-breaking)

# Reset the row index after sorting (cosmetic cleanup)
df.sort_values("price").reset_index(drop=True)
```

## GroupBy — Aggregate by Category

```python
# One aggregation per group
df.groupby("rating")["price"].mean()     # average price per rating
df.groupby("rating")["title"].count()    # number of books per rating

# Multiple aggregations at once (named columns)
summary = df.groupby("rating").agg(
    avg_price=("price", "mean"),
    book_count=("title", "count"),
    max_price=("price", "max"),
)
```

SQL equivalent: `SELECT rating, AVG(price), COUNT(*) FROM books GROUP BY rating`

## describe() — What Each Stat Means

```python
df.describe()
```

| Stat | Meaning |
|------|---------|
| `count` | Number of non-null values |
| `mean` | Average (sum / count) |
| `std` | Standard deviation — how spread out the values are |
| `min` | Smallest value |
| `25%` | First quartile — 25% of values are below this |
| `50%` | Median — half below, half above |
| `75%` | Third quartile — 75% of values are below this |
| `max` | Largest value |

## Mean vs Median

| | Mean | Median |
|--|------|--------|
| Formula | sum / count | middle value when sorted |
| Sensitive to outliers? | Yes | No |
| Best for | Symmetric data | Skewed data (salaries, prices) |

```python
df["price"].mean()    # average
df["price"].median()  # middle value
```

Rule of thumb: **When in doubt, report the median** for prices, income, or any metric that can have rare very high/low values.

## value_counts() — Frequency of Each Unique Value

```python
df["rating"].value_counts()          # count per unique value (sorted by frequency)
df["rating"].value_counts().sort_index()  # sort by the value instead
df["rating"].value_counts(normalize=True) # proportions (0.0–1.0) instead of counts
```

## Accessing Individual Values

```python
df["price"]              # whole column as a Series
df["price"].iloc[0]      # first element by position
df.loc[df["price"].idxmax()]   # row with the maximum price
df.loc[df["price"].idxmin()]   # row with the minimum price
```

## Common Patterns

```python
# Top N rows after sorting
df.sort_values("price", ascending=False).head(5)

# Filter then sort
df[df["rating"] >= 4].sort_values("price", ascending=False)

# Count how many rows match a condition
(df["price"] > 40).sum()   # True counts as 1, False as 0

# Add a new computed column
df["price_usd"] = df["price"] * 1.27

# Rename a column
df = df.rename(columns={"rating": "stars"})

# Drop a column
df = df.drop(columns=["unwanted_column"])
```
