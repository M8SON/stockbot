"""
Web search integration using Brave Search API
"""
import os
import requests
from loguru import logger

def web_search(query: str, count: int = 10) -> list:
    """
    Search the web using Brave Search API
    
    Args:
        query: Search query
        count: Number of results (default 10)
    
    Returns:
        List of search results with title, url, description
    """
    api_key = os.environ.get('BRAVE_SEARCH_API_KEY')
    if not api_key:
        raise ValueError("BRAVE_SEARCH_API_KEY not found")
    
    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": api_key
    }
    
    params = {
        "q": query,
        "count": count
    }
    
    try:
        response = requests.get(
            "https://api.search.brave.com/res/v1/web/search",
            headers=headers,
            params=params,
            timeout=10
        )
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        # Extract web results
        for item in data.get('web', {}).get('results', []):
            results.append({
                'title': item.get('title', ''),
                'url': item.get('url', ''),
                'description': item.get('description', ''),
                'age': item.get('age', '')
            })
        
        logger.info(f"Search '{query}' returned {len(results)} results")
        return results
        
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        return []


def format_search_results(results: list) -> str:
    """Format search results for Claude"""
    
    if not results:
        return "No results found."
    
    formatted = []
    for i, result in enumerate(results, 1):
        formatted.append(f"{i}. {result['title']}")
        formatted.append(f"   {result['url']}")
        formatted.append(f"   {result['description']}")
        if result.get('age'):
            formatted.append(f"   Age: {result['age']}")
        formatted.append("")
    
    return "\n".join(formatted)