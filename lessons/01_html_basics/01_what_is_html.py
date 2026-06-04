# Lesson 1: What does a webpage actually look like to Python?
#
# Before scraping anything, you need to understand what you're downloading.
# A webpage is just a text file written in HTML.
# Run this script to see the raw HTML of a real webpage.

import requests

url = "http://books.toscrape.com/"

response = requests.get(url)

print("=== Status Code ===")
print(response.status_code)  # 200 = success, 404 = not found, 403 = blocked

print("\n=== First 1000 characters of the HTML ===")
print(response.text[:1000])
