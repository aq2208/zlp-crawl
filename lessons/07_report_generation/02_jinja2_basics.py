# Lesson 07-02: Jinja2 Template Basics (no files needed)
# Learn the three core Jinja2 building blocks using in-memory template strings.
#
# WHY Jinja2:
#   - Keeps the template (HTML/Markdown structure) separate from Python logic.
#   - The same template can be rendered with different data to produce different
#     reports — great for automation.
#   - It's used by Flask, Django, Ansible, and many report generators.
#
# Three concepts:
#   {{ variable }}              — output the value of a variable
#   {% for item in items %}     — loop over a list
#   {% if condition %}          — conditional rendering

from jinja2 import Template

# ═══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 1: Variable substitution  {{ variable }}
# ═══════════════════════════════════════════════════════════════════════════════
# Template.render(**kwargs) passes Python variables into the template.
# {{ name }} is replaced with the string value of the 'name' variable.

tmpl1 = Template("Hello, {{ name }}! You have {{ count }} new messages.")

result1 = tmpl1.render(name="Alice", count=5)
print("Example 1 — Variable substitution:")
print(result1)
print()

# You can also use dot notation to access dict keys or object attributes:
tmpl1b = Template("Book: {{ book.title }} — £{{ book.price }}")
result1b = tmpl1b.render(book={"title": "Sapiens", "price": 54.23})
print(result1b)
print()

# ═══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 2: For loop  {% for item in items %}
# ═══════════════════════════════════════════════════════════════════════════════
# {% ... %} tags contain logic — they don't produce output by themselves.
# The loop body (between {% for %} and {% endfor %}) is rendered once per item.

tmpl2 = Template("""
Top books:
{% for book in books %}- {{ loop.index }}. {{ book.title }} (£{{ book.price }})
{% endfor %}""")

# loop.index is a special Jinja2 variable: current iteration number (1-based)
result2 = tmpl2.render(books=[
    {"title": "Sapiens",   "price": 54.23},
    {"title": "Set Me Free","price": 17.46},
    {"title": "Soumission","price": 50.10},
])
print("Example 2 — For loop:")
print(result2)

# ═══════════════════════════════════════════════════════════════════════════════
# EXAMPLE 3: Conditional  {% if condition %}
# ═══════════════════════════════════════════════════════════════════════════════
# Use {% if %} / {% elif %} / {% else %} / {% endif %} for branching.
# WHY useful in reports: show a warning label only for expensive books,
# highlight top-rated ones, etc.

tmpl3 = Template("""
Book Report:
{% for book in books %}  {{ book.title }}
    Price:  £{{ "%.2f"|format(book.price) }}
    Rating: {{ "★" * book.rating }}
    {% if book.price > 50 %}⚠ Premium price{% elif book.price < 20 %}✅ Budget pick{% else %}    Mid-range{% endif %}

{% endfor %}""")

result3 = tmpl3.render(books=[
    {"title": "Sapiens",            "price": 54.23, "rating": 5},
    {"title": "Starving Hearts",    "price": 13.99, "rating": 2},
    {"title": "Sharp Objects",      "price": 47.82, "rating": 4},
])
print("Example 3 — Conditional:")
print(result3)

# ═══════════════════════════════════════════════════════════════════════════════
# KEY TAKEAWAY
# ═══════════════════════════════════════════════════════════════════════════════
# When generating HTML reports (next lesson):
#   - Write the HTML/CSS structure as a Python string template.
#   - Pass the data (books list, stats dict, base64 chart strings) to render().
#   - Jinja2 fills in the blanks — Python logic stays in .py, structure in template.
print("All examples ran successfully.")
