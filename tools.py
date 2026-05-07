from langchain_core.tools import tool
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup as bs
from tavily import TavilyClient
import os
from rich import print
from typing import List

# Loading the Env variables
load_dotenv()
# Setting the API Key as env variable
os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY") or ""

tavily = TavilyClient()

@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information on a topic.
    Returns Title, URLs and snippet.
    """
    
    results = tavily.search(query=query, max_results=5)
    
    out = []
    
    # for r in results["results"]:
    #     out.append(
    #         f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content']}"
    #     )
        
    for r in results["results"]:
        out.append(
            f"{r['url']}"
        )

    return "\n-----\n".join(out)

@tool
def scrape_url(urls: str) -> str:
    """Scrape and return clean text content for a given URLs for deeper reading."""
    try:
        out = []
        url_list = urls.split("\n-----\n")
        
        for url in url_list:
            try:
                response = requests.get(url, timeout=8, headers={"User-Agent": "Mozilla/5.0"})
                
                if response.status_code != 200:
                    continue
                
                soup = bs(response.text, "html.parser")
                
                for tag in soup(["script", "style", "nav", "footer"]):
                    tag.decompose()
            
                out.append(soup.get_text(separator=" ", strip=True)[:3000])
            except Exception as e:
                print(f"Could not scrape URL: {str(e)}")
        
        return "\n--------\n".join(out)
    except Exception as e:
        return f"Could not scrape URL: {str(e)}"
    
