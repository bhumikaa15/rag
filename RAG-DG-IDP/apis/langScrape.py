from bs4 import BeautifulSoup
import requests
from langchain_community.document_loaders import WebBaseLoader
unreachable_pages=[]
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
}

# Step 1: Extract all links from a given webpage
def extract_links(url):
    response = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(response.text, "html.parser")

    links = set()
    for a_tag in soup.find_all("a", href=True):
        link = a_tag["href"]
        if link.startswith("http"):  # Ensure absolute URLs
            links.add(link)

    return list(links)

# Step 2: Use WebBaseLoader to load content from extracted links
def load_webpages(urls):
    try:
        loader = WebBaseLoader(urls)
        docs = loader.load()
        if not docs==None:
            return docs
    except:
        unreachable_pages.append(urls) 

# Example Usage
def crawl_and_scrape(main_url):
    #main_url = "https://playarena.in/"  # Replace with the target website
    extracted_links = extract_links(main_url)
    for link in extracted_links:
        print(f"Extracted Link: {link}")

    print("Total number of links:",len(extracted_links))

    # Limit to first 5 links for demonstration
    for link in extracted_links:
        extracted_docs=load_webpages(link)

    print("Total number of unreachable pages:",len(unreachable_pages))

    for pages in unreachable_pages:
        print(f"Unreachable pages:{pages}\n")
    # Print results
    for doc in extracted_docs:
        print(f"URL: {doc.metadata['source']}\nContent: {doc.page_content[:500]}\n")
    return extracted_docs