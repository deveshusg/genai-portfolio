import os

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

client = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)

def search_web(query: str):
    """
    Search web using Tavily.
    """

    return client.search(
        query=query,
        max_results=5
    )
