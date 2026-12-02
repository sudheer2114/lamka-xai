"""
LAMKA-XAI Web Search Service
Searches the web using DuckDuckGo when the local ChromaDB has no relevant results.
"""
from duckduckgo_search import DDGS
from typing import List, Optional
import logging
from urllib.parse import urlparse

from models.schemas import RetrievedSource

logger = logging.getLogger(__name__)

# Blocked domains that return irrelevant/non-Indian results
BLOCKED_DOMAINS = {
    "zhihu.com", "www.zhihu.com",
    "baidu.com", "www.baidu.com",
    "weibo.com", "www.weibo.com",
    "qq.com", "www.qq.com",
    "bilibili.com", "www.bilibili.com",
    "douban.com", "www.douban.com",
    "163.com", "www.163.com",
    "sohu.com", "www.sohu.com",
    "yahoo.co.jp", "www.yahoo.co.jp",
    "naver.com", "www.naver.com",
}

# Trusted Indian domains get a relevance boost
TRUSTED_DOMAINS = {
    ".gov.in", ".nic.in", "india.gov.in", "pib.gov.in",
    "myscheme.gov.in", "pmkisan.gov.in", "nrega.nic.in",
    "vikaspedia.in", "indiacode.nic.in",
}


def _is_blocked(url: str) -> bool:
    """Check if a URL belongs to a blocked domain."""
    try:
        domain = urlparse(url).netloc.lower()
        return any(domain.endswith(bd) for bd in BLOCKED_DOMAINS)
    except Exception:
        return False


def _is_trusted(url: str) -> bool:
    """Check if a URL belongs to a trusted Indian government domain."""
    try:
        domain = urlparse(url).netloc.lower()
        return any(td in domain for td in TRUSTED_DOMAINS)
    except Exception:
        return False


class WebSearchService:
    """
    Web search fallback for when ChromaDB has no relevant results.
    Uses DuckDuckGo (free, no API key needed).
    """

    def __init__(self):
        logger.info("WebSearchService initialized (DuckDuckGo).")

    def search(self, query: str, max_results: int = 5) -> List[RetrievedSource]:
        """
        Search the web for the given query.

        Args:
            query: The search query
            max_results: Maximum number of results to return

        Returns:
            List of RetrievedSource objects with web results
        """
        try:
            # Don't wrap in quotes — it causes DuckDuckGo to return irrelevant exact-match results
            # Add India + government context to keep results relevant
            search_query = f'{query} India government scheme site:.gov.in OR site:vikaspedia.in'
            logger.info(f"WebSearch: Searching the web for: {search_query}")

            results = []
            # Request extra results so we still have enough after filtering
            fetch_count = max_results * 3
            with DDGS() as ddgs:
                web_results = list(ddgs.text(search_query, region="in-en", max_results=fetch_count))

            rank = 0
            for result in web_results:
                if rank >= max_results:
                    break

                title = result.get("title", "Web Source")
                body = result.get("body", "")
                href = result.get("href", "")

                # Filter out blocked domains (Chinese, Japanese, Korean sites)
                if _is_blocked(href):
                    logger.debug(f"WebSearch: Blocked result from {href}")
                    continue

                # Build content from the search result
                content = f"{title}\n{body}"

                # Give trusted Indian government sites a relevance boost
                base_score = 0.85 if _is_trusted(href) else 0.75
                score = round(base_score - (rank * 0.05), 3)

                results.append(RetrievedSource(
                    content=content,
                    source_name=f"[WEB] {title}",
                    relevance_score=score,
                    metadata={
                        "source_type": "web",
                        "url": href,
                        "title": title
                    }
                ))
                rank += 1

            logger.info(f"WebSearch: Found {len(results)} relevant web results (filtered from {len(web_results)} raw).")
            return results

        except Exception as e:
            logger.error(f"WebSearch failed: {e}")
            return []


# Singleton instance
web_search_service = WebSearchService()
