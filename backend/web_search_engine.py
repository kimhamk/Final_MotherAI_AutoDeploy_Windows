"""
Mother AI - Web Search Engine
Allows Mother AI to search and browse the web for information
"""
import os
import re
import asyncio
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from dotenv import load_dotenv
import httpx
from bs4 import BeautifulSoup

load_dotenv()

logger = logging.getLogger(__name__)


class WebSearchEngine:
    """Web Search Engine for Mother AI - Web browsing capabilities"""
    
    def __init__(self):
        self.api_key = os.environ.get("EMERGENT_LLM_KEY")
        self.search_history: List[Dict] = []
        self.max_history = 100
        self._http_client = None
        
    def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client"""
        if self._http_client is None:
            self._http_client = httpx.AsyncClient(
                timeout=30.0,
                follow_redirects=True,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                }
            )
        return self._http_client
    
    async def search_web(self, query: str, num_results: int = 5) -> Dict[str, Any]:
        """
        Search the web using DuckDuckGo (no API key required)
        Returns summarized results
        """
        try:
            client = self._get_client()
            
            # Use DuckDuckGo HTML search (no API needed)
            search_url = f"https://html.duckduckgo.com/html/?q={query}"
            
            response = await client.get(search_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            # Parse DuckDuckGo results
            for result in soup.select('.result')[:num_results]:
                title_elem = result.select_one('.result__title')
                snippet_elem = result.select_one('.result__snippet')
                link_elem = result.select_one('.result__url')
                
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                    url = link_elem.get_text(strip=True) if link_elem else ""
                    
                    results.append({
                        "title": title,
                        "snippet": snippet,
                        "url": url
                    })
            
            search_result = {
                "success": True,
                "query": query,
                "num_results": len(results),
                "results": results,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            # Log to history
            self._add_to_history("search", query, search_result)
            
            return search_result
            
        except Exception as e:
            logger.error(f"Web search error: {e}")
            return {
                "success": False,
                "query": query,
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
    
    async def fetch_webpage(self, url: str, extract_text: bool = True) -> Dict[str, Any]:
        """
        Fetch and extract content from a webpage
        """
        try:
            # Validate URL
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            client = self._get_client()
            response = await client.get(url)
            response.raise_for_status()
            
            result = {
                "success": True,
                "url": url,
                "status_code": response.status_code,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            if extract_text:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Remove script and style elements
                for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
                    element.decompose()
                
                # Get title
                title = soup.find('title')
                result["title"] = title.get_text(strip=True) if title else ""
                
                # Get meta description
                meta_desc = soup.find('meta', attrs={'name': 'description'})
                result["description"] = meta_desc.get('content', '') if meta_desc else ""
                
                # Get main content
                main_content = soup.find('main') or soup.find('article') or soup.find('body')
                if main_content:
                    # Get text and clean it
                    text = main_content.get_text(separator='\n', strip=True)
                    # Limit text length
                    result["content"] = text[:10000] if len(text) > 10000 else text
                    result["content_length"] = len(text)
                else:
                    result["content"] = ""
                    result["content_length"] = 0
            else:
                result["raw_html_length"] = len(response.text)
            
            # Log to history
            self._add_to_history("fetch", url, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Webpage fetch error: {e}")
            return {
                "success": False,
                "url": url,
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
    
    async def search_and_summarize(self, query: str, num_results: int = 3) -> Dict[str, Any]:
        """
        Search web and provide a summary using LLM
        """
        # First, search the web
        search_result = await self.search_web(query, num_results)
        
        if not search_result.get("success") or not search_result.get("results"):
            return search_result
        
        # Fetch content from top results
        contents = []
        for result in search_result["results"][:num_results]:
            if result.get("url"):
                try:
                    page = await self.fetch_webpage(result["url"])
                    if page.get("success") and page.get("content"):
                        contents.append({
                            "title": page.get("title", result.get("title", "")),
                            "url": result["url"],
                            "content": page.get("content", "")[:2000]  # Limit per page
                        })
                except Exception:
                    pass
        
        # Summarize with LLM if available
        summary = None
        if self.api_key and contents:
            try:
                from emergentintegrations.llm.chat import LlmChat, UserMessage
                
                chat = LlmChat(
                    api_key=self.api_key,
                    session_id="web-search-summary",
                    system_message="Tu es un assistant qui résume les informations web de manière concise et précise. Fournis un résumé structuré des informations trouvées."
                )
                chat.with_model("openai", "gpt-4o-mini")
                
                context = f"Question: {query}\n\nSources:\n"
                for c in contents:
                    context += f"\n--- {c['title']} ({c['url']}) ---\n{c['content'][:1500]}\n"
                
                prompt = f"{context}\n\nRésume les informations pertinentes pour répondre à la question."
                response = await chat.send_message(UserMessage(text=prompt))
                summary = response
                
            except Exception as e:
                logger.error(f"LLM summarization error: {e}")
        
        return {
            "success": True,
            "query": query,
            "search_results": search_result["results"],
            "fetched_content": contents,
            "summary": summary,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    def _add_to_history(self, action_type: str, query_or_url: str, result: Dict) -> None:
        """Add action to search history"""
        self.search_history.append({
            "type": action_type,
            "input": query_or_url,
            "success": result.get("success", False),
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # Keep history limited
        if len(self.search_history) > self.max_history:
            self.search_history = self.search_history[-self.max_history:]
    
    def get_history(self, limit: int = 20) -> List[Dict]:
        """Get recent search history"""
        return self.search_history[-limit:]
    
    async def close(self):
        """Close HTTP client"""
        if self._http_client:
            await self._http_client.aclose()
            self._http_client = None


# Global instance
_web_search_engine: Optional[WebSearchEngine] = None


def get_web_search_engine() -> WebSearchEngine:
    global _web_search_engine
    if _web_search_engine is None:
        _web_search_engine = WebSearchEngine()
    return _web_search_engine
