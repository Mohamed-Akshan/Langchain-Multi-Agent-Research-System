from langchain.tools import tool
import os
from dotenv import load_dotenv
from tavily import TavilyClient
import requests
from bs4 import BeautifulSoup


load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def search_query(query: str) -> str:
    """Search the web using Tavily and return top results."""
    
    results = tavily.search(query=query, max_results=5)

    out = []

    for r in results["results"]:
        out.append(
            f"Title: {r.get('title')}\nURL: {r.get('url')}\nSnippet: {r.get('content', '')[:300]}"
        )

    return "\n-----\n".join(out)

@tool
def scrape_website(url: str) -> str:
    """Scrape a webpage and return clean text content."""

    try:
        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove unwanted tags
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        # Extract text
        text = soup.get_text(separator="\n")

        # Clean empty lines
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        return "\n".join(lines[:2000])  # limit output size

    except Exception as e:
        return f"Error scraping website: {str(e)}"