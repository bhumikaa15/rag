import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Set target URL
base_url = "https://www.canaraengineering.in/"  # Change this to the target site
headers = {"User-Agent": "Mozilla/5.0"}

# Get the page content
response = requests.get(base_url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")

# Extract all links
links = set()
for a_tag in soup.find_all("a", href=True):
    full_link = urljoin(base_url, a_tag["href"])  # Ensure absolute URL
    if full_link.startswith(base_url):  # Keep only internal links
        links.add(full_link)

# Scrape text from each link
for link in links:
    try:
        page = requests.get(link, headers=headers)
        page_soup = BeautifulSoup(page.text, "html.parser")
        text = page_soup.get_text()
        print(f"Content from {link}:\n{text[:500]}\n{'-'*80}\n")  # Print first 500 chars
    except Exception as e:
        print(f"Failed to scrape {link}: {e}")
