"""
Mother AI - Enhanced Web Search Engine
Uses multiple search methods for reliable results
"""
import os
import re
import asyncio
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from urllib.parse import quote_plus
import httpx
from bs4 import BeautifulSoup

load_dotenv = __import__('dotenv').load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)


class EnhancedWebSearch:
    """Enhanced web search with multiple fallback methods"""
    
    def __init__(self):
        self.api_key = os.environ.get("EMERGENT_LLM_KEY")
        self.search_history: List[Dict] = []
        self._http_client = None
        
    async def _get_client(self) -> httpx.AsyncClient:
        if self._http_client is None or self._http_client.is_closed:
            self._http_client = httpx.AsyncClient(
                timeout=30.0,
                follow_redirects=True,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                    "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
                }
            )
        return self._http_client
    
    async def search(self, query: str, num_results: int = 5) -> Dict[str, Any]:
        """Search using multiple methods with fallbacks"""
        
        # Try method 1: Brave Search (no API key needed for basic)
        result = await self._search_brave(query, num_results)
        if result["success"] and result.get("results"):
            return result
        
        # Try method 2: Bing scraping
        result = await self._search_bing(query, num_results)
        if result["success"] and result.get("results"):
            return result
        
        # Try method 3: DuckDuckGo Lite
        result = await self._search_ddg_lite(query, num_results)
        if result["success"] and result.get("results"):
            return result
        
        # Try method 4: Google scraping (last resort)
        result = await self._search_google(query, num_results)
        return result
    
    async def _search_brave(self, query: str, num_results: int) -> Dict[str, Any]:
        """Search using Brave Search"""
        try:
            client = await self._get_client()
            url = f"https://search.brave.com/search?q={quote_plus(query)}&source=web"
            
            response = await client.get(url)
            if response.status_code != 200:
                return {"success": False, "error": f"Brave returned {response.status_code}"}
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for item in soup.select('.snippet')[:num_results]:
                title_el = item.select_one('.title')
                desc_el = item.select_one('.snippet-description')
                url_el = item.select_one('.result-header')
                
                if title_el:
                    results.append({
                        "title": title_el.get_text(strip=True),
                        "snippet": desc_el.get_text(strip=True) if desc_el else "",
                        "url": url_el.get('href', '') if url_el else "",
                        "source": "brave"
                    })
            
            return self._format_result(query, results, "brave")
            
        except Exception as e:
            logger.debug(f"Brave search error: {e}")
            return {"success": False, "error": str(e)}
    
    async def _search_bing(self, query: str, num_results: int) -> Dict[str, Any]:
        """Search using Bing"""
        try:
            client = await self._get_client()
            url = f"https://www.bing.com/search?q={quote_plus(query)}&count={num_results}"
            
            response = await client.get(url)
            if response.status_code != 200:
                return {"success": False, "error": f"Bing returned {response.status_code}"}
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for item in soup.select('.b_algo')[:num_results]:
                title_el = item.select_one('h2 a')
                desc_el = item.select_one('.b_caption p')
                
                if title_el:
                    results.append({
                        "title": title_el.get_text(strip=True),
                        "snippet": desc_el.get_text(strip=True) if desc_el else "",
                        "url": title_el.get('href', ''),
                        "source": "bing"
                    })
            
            return self._format_result(query, results, "bing")
            
        except Exception as e:
            logger.debug(f"Bing search error: {e}")
            return {"success": False, "error": str(e)}
    
    async def _search_ddg_lite(self, query: str, num_results: int) -> Dict[str, Any]:
        """Search using DuckDuckGo Lite"""
        try:
            client = await self._get_client()
            url = f"https://lite.duckduckgo.com/lite/?q={quote_plus(query)}"
            
            response = await client.get(url)
            if response.status_code != 200:
                return {"success": False, "error": f"DDG returned {response.status_code}"}
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            # DDG Lite has a different structure
            links = soup.select('a.result-link')[:num_results]
            snippets = soup.select('.result-snippet')[:num_results]
            
            for i, link in enumerate(links):
                snippet_text = snippets[i].get_text(strip=True) if i < len(snippets) else ""
                results.append({
                    "title": link.get_text(strip=True),
                    "snippet": snippet_text,
                    "url": link.get('href', ''),
                    "source": "duckduckgo"
                })
            
            return self._format_result(query, results, "duckduckgo")
            
        except Exception as e:
            logger.debug(f"DDG Lite search error: {e}")
            return {"success": False, "error": str(e)}
    
    async def _search_google(self, query: str, num_results: int) -> Dict[str, Any]:
        """Search using Google (last resort)"""
        try:
            client = await self._get_client()
            url = f"https://www.google.com/search?q={quote_plus(query)}&num={num_results}&hl=fr"
            
            response = await client.get(url)
            if response.status_code != 200:
                return {"success": False, "error": f"Google returned {response.status_code}"}
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for item in soup.select('div.g')[:num_results]:
                title_el = item.select_one('h3')
                link_el = item.select_one('a')
                desc_el = item.select_one('.VwiC3b')
                
                if title_el and link_el:
                    href = link_el.get('href', '')
                    if href.startswith('/url?q='):
                        href = href.split('/url?q=')[1].split('&')[0]
                    
                    results.append({
                        "title": title_el.get_text(strip=True),
                        "snippet": desc_el.get_text(strip=True) if desc_el else "",
                        "url": href,
                        "source": "google"
                    })
            
            return self._format_result(query, results, "google")
            
        except Exception as e:
            logger.debug(f"Google search error: {e}")
            return {"success": False, "error": str(e), "results": []}
    
    def _format_result(self, query: str, results: List[Dict], source: str) -> Dict[str, Any]:
        """Format search results"""
        result = {
            "success": len(results) > 0,
            "query": query,
            "num_results": len(results),
            "results": results,
            "source": source,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        self.search_history.append({
            "query": query,
            "source": source,
            "num_results": len(results),
            "timestamp": result["timestamp"]
        })
        
        if len(self.search_history) > 100:
            self.search_history = self.search_history[-50:]
        
        return result
    
    async def fetch_page(self, url: str) -> Dict[str, Any]:
        """Fetch and extract content from a URL"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            client = await self._get_client()
            response = await client.get(url)
            
            if response.status_code != 200:
                return {"success": False, "error": f"HTTP {response.status_code}"}
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove unwanted elements
            for el in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'iframe']):
                el.decompose()
            
            title = soup.find('title')
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            
            main = soup.find('main') or soup.find('article') or soup.find('body')
            content = main.get_text(separator='\n', strip=True) if main else ""
            
            return {
                "success": True,
                "url": url,
                "title": title.get_text(strip=True) if title else "",
                "description": meta_desc.get('content', '') if meta_desc else "",
                "content": content[:15000],
                "content_length": len(content),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            return {"success": False, "url": url, "error": str(e)}
    
    async def search_and_summarize(self, query: str, num_results: int = 3) -> Dict[str, Any]:
        """Search and get AI-powered summary"""
        search_result = await self.search(query, num_results)
        
        if not search_result.get("success") or not search_result.get("results"):
            return search_result
        
        # Fetch content from results
        contents = []
        for r in search_result["results"][:3]:
            if r.get("url"):
                try:
                    page = await self.fetch_page(r["url"])
                    if page.get("success"):
                        contents.append({
                            "title": page.get("title") or r.get("title", ""),
                            "url": r["url"],
                            "content": page.get("content", "")[:3000]
                        })
                except:
                    pass
        
        # Summarize with LLM
        summary = None
        if self.api_key and contents:
            try:
                from emergentintegrations.llm.chat import LlmChat, UserMessage
                
                chat = LlmChat(
                    api_key=self.api_key,
                    session_id="web-summary",
                    system_message="Tu es un assistant qui résume les informations web. Sois concis et précis."
                )
                chat.with_model("gemini", "gemini-3-flash-preview")
                
                context = f"Question: {query}\n\nSources:\n"
                for c in contents:
                    context += f"\n--- {c['title']} ---\n{c['content'][:2000]}\n"
                
                response = await chat.send_message(UserMessage(text=f"{context}\n\nRésume les informations pertinentes."))
                summary = response
                
            except Exception as e:
                logger.error(f"Summary error: {e}")
        
        return {
            "success": True,
            "query": query,
            "search_results": search_result["results"],
            "fetched_content": contents,
            "summary": summary,
            "source": search_result.get("source"),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    def get_history(self, limit: int = 20) -> List[Dict]:
        return self.search_history[-limit:]
    
    async def close(self):
        if self._http_client:
            await self._http_client.aclose()


# Global instance
_enhanced_search: Optional[EnhancedWebSearch] = None

def get_enhanced_search() -> EnhancedWebSearch:
    global _enhanced_search
    if _enhanced_search is None:
        _enhanced_search = EnhancedWebSearch()
    return _enhanced_search
