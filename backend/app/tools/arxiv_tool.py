import httpx
import xml.etree.ElementTree as ET
from urllib.parse import quote


ARXIV_API = "http://export.arxiv.org/api/query"
NS = {"atom": "http://www.w3.org/2005/Atom"}


async def arxiv_search(query: str, max_papers: int = 5, category: str = "") -> list[dict]:
    search_query = f"all:{quote(query)}"
    if category:
        search_query = f"cat:{category} AND {search_query}"

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(
            ARXIV_API,
            params={
                "search_query": search_query,
                "start": 0,
                "max_results": max_papers,
                "sortBy": "relevance",
            },
        )
        resp.raise_for_status()

    root = ET.fromstring(resp.text)
    papers = []

    for entry in root.findall("atom:entry", NS)[:max_papers]:
        paper_id = entry.findtext("atom:id", default="", namespaces=NS).split("/abs/")[-1]
        title = entry.findtext("atom:title", default="", namespaces=NS).strip()
        summary = entry.findtext("atom:summary", default="", namespaces=NS).strip()
        authors = [
            a.findtext("atom:name", default="", namespaces=NS)
            for a in entry.findall("atom:author", NS)
        ]
        published = entry.findtext("atom:published", default="", namespaces=NS)[:10]

        papers.append({
            "id": paper_id,
            "title": title,
            "authors": authors[:5],
            "published": published,
            "summary": summary[:600],
            "url": f"https://arxiv.org/abs/{paper_id}",
            "pdf_url": f"https://arxiv.org/pdf/{paper_id}",
        })

    return papers
