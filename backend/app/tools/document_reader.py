import httpx
import re
from html.parser import HTMLParser


class _TextExtractor(HTMLParser):
    SKIP_TAGS = {"script", "style", "nav", "footer", "header", "aside"}

    def __init__(self):
        super().__init__()
        self._skip = 0
        self.chunks: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP_TAGS:
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP_TAGS and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            text = data.strip()
            if text:
                self.chunks.append(text)


async def fetch_url(url: str, max_chars: int = 8000) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; NexusResearchBot/1.0)",
        "Accept": "text/html,application/xhtml+xml,text/plain",
    }
    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        try:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            content_type = resp.headers.get("content-type", "")

            if "text/plain" in content_type:
                return resp.text[:max_chars]

            parser = _TextExtractor()
            parser.feed(resp.text)
            raw = " ".join(parser.chunks)
            # Collapse whitespace
            clean = re.sub(r"\s{2,}", " ", raw)
            return clean[:max_chars]

        except Exception as exc:
            return f"[fetch_url error for {url}]: {exc}"
