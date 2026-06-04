---
vault_path: "Data Engineering/05 - Report Generation/HTML Reports with Jinja2.md"
tags: [data-engineering, jinja2, html, report-generation, python]
---

# HTML Reports with Jinja2

## 1. Jinja2 Template Syntax

Jinja2 templates are plain strings (or files) containing special tags that
get replaced when you call `Template.render(...)`.

### Three core tag types

| Tag | Purpose | Example |
|-----|---------|---------|
| `{{ expr }}` | Output a value | `{{ book.title }}` |
| `{% stmt %}` | Logic (loop / if) | `{% for b in books %}` |
| `{# ... #}` | Comment (no output) | `{# TODO: fix this #}` |

### Variable substitution
```python
from jinja2 import Template

tmpl = Template("Hello, {{ name }}!")
print(tmpl.render(name="Alice"))   # → Hello, Alice!

# Dot notation works for dicts and objects
tmpl2 = Template("{{ book.title }} costs £{{ book.price }}")
tmpl2.render(book={"title": "Sapiens", "price": 54.23})
```

### For loop
```python
tmpl = Template("""
{% for item in items %}
  {{ loop.index }}. {{ item }}
{% endfor %}""")
tmpl.render(items=["a", "b", "c"])
```
`loop.index` — 1-based counter (Jinja2 built-in)

### Conditional
```python
tmpl = Template("""
{% if price > 50 %}expensive
{% elif price < 20 %}cheap
{% else %}mid-range{% endif %}""")
```

### Filters
```python
{{ value | format("%.2f") }}    # number formatting
{{ text | upper }}              # built-in filter
{{ items | length }}            # list length
```

---

## 2. Base64 Chart Embedding

### Pattern: chart → BytesIO → base64 → HTML `<img>`

```python
import io, base64, matplotlib.pyplot as plt

def fig_to_base64(fig) -> str:
    buf = io.BytesIO()                           # in-memory "file"
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)                                  # rewind before reading
    return base64.b64encode(buf.read()).decode("utf-8")

# In the Jinja2 template:
# <img src="data:image/png;base64,{{ chart_b64 }}" alt="chart">
```

**Why base64?**
- `<img src="chart.png">` breaks if the PNG is moved.
- `<img src="data:image/png;base64,...">` is stored inside the HTML.
- The resulting file is portable — email it, archive it, no broken links.

---

## 3. HTML Report Structure

```python
TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ title }}</title>
  <style>/* all CSS inline — no CDN */</style>
</head>
<body>
  <header>...</header>
  <main>
    <!-- Executive Summary -->
    <!-- Key Stats (card grid) -->
    <!-- Charts (base64 images) -->
    <!-- Data Table ({% for %} loop) -->
  </main>
  <footer>Generated: {{ generated_at }}</footer>
</body>
</html>"""

from jinja2 import Template
from datetime import datetime

html = Template(TEMPLATE).render(
    title="My Report",
    generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    books=df.to_dict("records"),   # DataFrame → list of dicts for Jinja2
    stats=stats_dict,
    chart1=fig_to_base64(fig1),
)

with open("report.html", "w", encoding="utf-8") as f:
    f.write(html)
```

---

## 4. Inline CSS Patterns for Reports

```css
/* Stat cards — responsive grid */
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 16px;
}

/* Alternating table rows */
tbody tr:nth-child(even) td { background: #f8fafc; }
tbody tr:hover td           { background: #eef4fb; }

/* Coloured left border for section headers */
h2 { border-left: 5px solid #4A90D9; padding-left: 12px; }
```

---

## 5. Markdown Reports

For plain-text output (version-control friendly, renders on GitHub/Obsidian):

```python
lines = []
lines.append("# Report Title")
lines.append("\n## Summary\n")
lines.append("| Metric | Value |")
lines.append("|--------|-------|")
lines.append(f"| Count | {count} |")

report = "\n".join(lines)
with open("report.md", "w") as f:
    f.write(report)
```

---

## 6. Full Pipeline

```
get_books()
    │
    ├─→ compute stats (count, mean, min, max)
    │
    ├─→ matplotlib figures
    │       └─→ fig_to_base64()  ─→ base64 strings
    │
    └─→ Jinja2 Template.render(stats, books, chart1, chart2, ...)
                └─→ write HTML to disk
```

**Key principle:** keep data processing in Python, keep structure in the template.
Changing the visual layout never requires touching the scraping or stats code.
