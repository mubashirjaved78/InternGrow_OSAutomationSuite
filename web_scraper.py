"""
Cortex - Targeted Web Scraper Module
Fetches a URL and extracts specific elements (links, headings, images,
or a custom CSS selector) using requests + BeautifulSoup.
"""

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CortexScraper/1.0"
}


def scrape(url: str, target: str, custom_selector: str = None) -> dict:
    """
    Fetches the page at `url` and extracts the requested elements.

    target: one of "Links", "Headings", "Images", "Paragraphs", "Custom"
    custom_selector: a CSS selector string, used only when target == "Custom"

    Returns: {"results": [...], "count": int, "error": str_or_None}
    """
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
    except requests.exceptions.Timeout:
        return {"results": [], "count": 0, "error": "Request timed out."}
    except requests.exceptions.RequestException as e:
        return {"results": [], "count": 0, "error": f"Could not fetch URL: {e}"}

    soup = BeautifulSoup(response.text, "html.parser")

    try:
        if target == "Links":
            elements = soup.find_all("a", href=True)
            results = [f"{a.get_text(strip=True) or '(no text)'} → {a['href']}" for a in elements]

        elif target == "Headings":
            elements = soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])
            results = [f"[{el.name.upper()}] {el.get_text(strip=True)}" for el in elements if el.get_text(strip=True)]

        elif target == "Images":
            elements = soup.find_all("img")
            results = [img.get("src", "(no src)") for img in elements if img.get("src")]

        elif target == "Paragraphs":
            elements = soup.find_all("p")
            results = [p.get_text(strip=True) for p in elements if len(p.get_text(strip=True)) > 20]

        elif target == "Custom":
            if not custom_selector:
                return {"results": [], "count": 0, "error": "No CSS selector provided."}
            elements = soup.select(custom_selector)
            results = [el.get_text(strip=True) for el in elements if el.get_text(strip=True)]

        else:
            return {"results": [], "count": 0, "error": "Invalid target type."}

        return {"results": results, "count": len(results), "error": None}

    except Exception as e:
        return {"results": [], "count": 0, "error": f"Scraping error: {e}"}
