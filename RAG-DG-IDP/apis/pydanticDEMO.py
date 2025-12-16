
from pydantic import BaseModel, Field
from enum import Enum
from datetime import datetime
from pydantic import HttpUrl
from typing import List

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from bs4 import BeautifulSoup
import requests
from typing import Dict, List

class WebScrapeResponse(BaseModel):
    documents: List[dict] = Field(..., description="List of scraped documents.")

class WebScrapeRequest(BaseModel):
    link: HttpUrl = Field(..., description="The URL to scrape.")
    #link: str

@app.get("/scrape")
async def scrape(url: str = Query(..., description="URL to scrape")):
    """Endpoint to scrape data from a URL."""
    return scrape_data(url)

def scrape_data(url: str) -> Dict[str, List[str]]:
    """Scrapes data from a given URL."""
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise HTTPError for bad responses (4xx or 5xx)
        soup = BeautifulSoup(response.content, "html.parser")

        # Example: Extract all paragraph text. You can customize this part.
        paragraphs = [p.text.strip() for p in soup.find_all("p")]
        headings = [h.text.strip() for h in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])]
        links = [a.get('href') for a in soup.find_all('a') if a.get('href')]

        return {"paragraphs": paragraphs, "headings": headings, "links": links}

    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Error fetching URL: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
