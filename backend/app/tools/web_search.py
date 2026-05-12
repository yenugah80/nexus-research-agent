import httpx
import os
from typing import Any


async def web_search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    brave_key = os.getenv("BRAVE_SEARCH_API_KEY", "")
    if brave_key:
        return await _brave_search(query, max_results, brave_key)
    return await _ddg_search(query, max_results)


async def _brave_search(query: str, max_results: int, api_key: str) -> list[dict]:
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            "https://api.search.brave.com/res/v1/web/search",
            headers={"Accept": "application/json", "X-Subscription-Token": api_key},
            params={"q": query, "count": max_results},
        )
        resp.raise_for_status()
        data = resp.json()

    return [
        {
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "description": r.get("description", ""),
        }
        for r in data.get("web", {}).get("results", [])[:max_results]
    ]


async def _ddg_search(query: str, max_results: int) -> list[dict]:
    """DuckDuckGo instant answer API (no key required, limited results)."""
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            "https://api.duckduckgo.com/",
            params={"q": query, "format": "json", "no_redirect": 1, "no_html": 1},
        )
        resp.raise_for_status()
        data = resp.json()

    results = []
    if data.get("AbstractText"):
        results.append({
            "title": data.get("Heading", query),
            "url": data.get("AbstractURL", ""),
            "description": data["AbstractText"],
        })

    for topic in data.get("RelatedTopics", [])[:max_results - len(results)]:
        if isinstance(topic, dict) and topic.get("Text"):
            results.append({
                "title": topic.get("Text", "")[:80],
                "url": topic.get("FirstURL", ""),
                "description": topic.get("Text", ""),
            })

    return results[:max_results]
