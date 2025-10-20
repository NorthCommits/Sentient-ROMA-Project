"""
Web search tool using Tavily API.
Provides structured search results for research tasks.
"""

import os
from typing import List, Dict, Optional
from tavily import TavilyClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class WebSearch:
    """
    Web search client using Tavily API for research tasks.
    """
    
    def __init__(self, max_results: int = 5):
        """
        Initialize the web search client.
        
        Args:
            max_results: Maximum number of search results to return
        """
        self.client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        self.max_results = max_results
    
    def search(self, query: str, num_results: Optional[int] = None) -> List[Dict]:
        """
        Perform a web search and return structured results.
        
        Args:
            query: Search query string
            num_results: Number of results to return (overrides max_results)
            
        Returns:
            List of dictionaries containing search results with title, content, url
            
        Raises:
            Exception: If search fails
        """
        try:
            results = self.client.search(
                query=query,
                search_depth="basic",
                max_results=num_results or self.max_results
            )
            
            # Format results consistently
            formatted_results = []
            for result in results.get("results", []):
                formatted_results.append({
                    "title": result.get("title", ""),
                    "content": result.get("content", ""),
                    "url": result.get("url", ""),
                    "score": result.get("score", 0.0)
                })
            
            return formatted_results
            
        except Exception as e:
            raise Exception(f"Web search failed: {str(e)}")
    
    def is_available(self) -> bool:
        """
        Check if the search client is properly configured.
        
        Returns:
            True if API key is available, False otherwise
        """
        return os.getenv("TAVILY_API_KEY") is not None
    
    def format_results(self, results: List[Dict]) -> str:
        """
        Format search results into a readable string.
        
        Args:
            results: List of search result dictionaries
            
        Returns:
            Formatted string of search results
        """
        if not results:
            return "No search results found."
        
        formatted = []
        for i, result in enumerate(results, 1):
            formatted.append(f"{i}. {result['title']}")
            formatted.append(f"   URL: {result['url']}")
            formatted.append(f"   Content: {result['content'][:200]}...")
            formatted.append("")
        
        return "\n".join(formatted)
