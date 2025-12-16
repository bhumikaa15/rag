from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

# Setup Selenium
options = Options()
options.add_argument("--headless")  # Run without opening browser
service = Service("path/to/chromedriver")  # Update with your chromedriver path
driver = webdriver.Chrome(service=service, options=options)

# Visit website
base_url = "https://www.canaraengineering.in"  # Change this
driver.get(base_url)
time.sleep(3)  # Allow page to load

# Extract all links
links = set()
for a_tag in driver.find_elements(By.TAG_NAME, "a"):
    link = a_tag.get_attribute("href")
    if link and link.startswith(base_url):  # Only internal links
        links.add(link)

# Scrape text from each link
for link in links:
    try:
        driver.get(link)
        time.sleep(2)  # Allow page to load
        text = driver.find_element(By.TAG_NAME, "body").text
        print(f"Content from {link}:\n{text[:500]}\n{'-'*80}\n")  # Print first 500 chars
    except Exception as e:
        print(f"Failed to scrape {link}: {e}")

driver.quit()

