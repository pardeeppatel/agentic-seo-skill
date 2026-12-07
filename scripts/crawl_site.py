#!/usr/bin/env python3
"""Multi-page internal site crawler using Python stdlib.

Checks HTTP status codes, redirect chains, broken internal links, duplicate
titles/meta descriptions, missing H1s, and thin-content pages.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict, deque
from html.parser import HTMLParser
from typing import Any


USER_AGENT = "Mozilla/5.0 (compatible; AgenticSEOSkill/1.0)"


class CrawlParser(HTMLParser):
    """Extract links and core on-page signals for each crawled URL."""

    def __init__(self, base_url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.base_host = urllib.parse.urlparse(base_url).netloc.lower()
        self.in_title = False
        self.title_parts: list[str] = []
        self.meta_desc = ""
        self.canonical = ""
        self.meta_robots = ""
        self.h1_count = 0
        self.skip_depth = 0
        self.text_parts: list[str] = []
        self.internal_links: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if tag == "title":
            self.in_title = True
        elif tag in ("script", "style", "noscript"):
            self.skip_depth += 1
        elif tag == "meta":
            name = attr_map.get("name", "").lower()
            if name == "description":
                self.meta_desc = attr_map.get("content", "").strip()
            elif name == "robots":
                self.meta_robots = attr_map.get("content", "").strip()
        elif tag == "link":
            if "canonical" in attr_map.get("rel", "").lower().split():
                self.canonical = attr_map.get("href", "").strip()
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "a":
            href = attr_map.get("href", "").strip()
            if href and not href.startswith(("#", "mailto:", "tel:", "javascript:")):
                resolved = urllib.parse.urljoin(self.base_url, href)
                parsed = urllib.parse.urlparse(resolved)
                if parsed.scheme in ("http", "https") and parsed.netloc.lower() == self.base_host:
                    clean = parsed._replace(fragment="").geturl()
                    self.internal_links.add(clean)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self.in_title = False
        elif tag in ("script", "style", "noscript"):
            self.skip_depth = max(0, self.skip_depth - 1)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.skip_depth == 0:
            self.text_parts.append(data)


def crawl_site(start_url: str, max_pages: int = 30, timeout: int = 10) -> dict[str, Any]:
    """BFS crawl internal HTML pages up to max_pages."""
    if not start_url.startswith(("http://", "https://")):
        start_url = "https://" + start_url

    queue: deque[str] = deque([start_url])
    visited: set[str] = set()
    pages: list[dict[str, Any]] = []
    broken_links: list[dict[str, Any]] = []
    titles_map: dict[str, list[str]] = defaultdict(list)
    descs_map: dict[str, list[str]] = defaultdict(list)

    while queue and len(visited) < max_pages:
        url = queue.popleft()
        if url in visited:
            continue
        visited.add(url)

        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status = resp.getcode()
                final_url = resp.geturl()
                ctype = resp.headers.get("Content-Type", "").lower()
                if "text/html" not in ctype:
                    pages.append({"url": url, "status": status, "content_type": ctype})
                    continue
                charset = resp.headers.get_content_charset() or "utf-8"
                html = resp.read().decode(charset, errors="replace")
        except urllib.error.HTTPError as exc:
            broken_links.append({"url": url, "status": exc.code, "error": str(exc.reason)})
            continue
        except Exception as exc:  # noqa: BLE001
            broken_links.append({"url": url, "status": None, "error": str(exc)})
            continue

        parser = CrawlParser(final_url)
        parser.feed(html)
        title = " ".join("".join(parser.title_parts).split())
        words = len(re.findall(r"\b\w+\b", " ".join(parser.text_parts)))

        if title:
            titles_map[title].append(final_url)
        if parser.meta_desc:
            descs_map[parser.meta_desc].append(final_url)

        pages.append(
            {
                "url": final_url,
                "status": status,
                "redirected": url.rstrip("/") != final_url.rstrip("/"),
                "title": title,
                "meta_description_len": len(parser.meta_desc),
                "canonical": parser.canonical,
                "meta_robots": parser.meta_robots,
                "h1_count": parser.h1_count,
                "word_count": words,
                "out_links_found": len(parser.internal_links),
            }
        )

        for link in sorted(parser.internal_links):
            if link not in visited and len(visited) + len(queue) < max_pages * 3:
                queue.append(link)

    duplicate_titles = {k: v for k, v in titles_map.items() if len(v) > 1}
    duplicate_descs = {k: v for k, v in descs_map.items() if len(v) > 1}
    thin_pages = [p["url"] for p in pages if p.get("word_count", 999) < 300]
    missing_h1 = [p["url"] for p in pages if p.get("h1_count") == 0]

    return {
        "start_url": start_url,
        "pages_crawled": len(pages),
        "broken_count": len(broken_links),
        "broken_links": broken_links,
        "duplicate_titles": duplicate_titles,
        "duplicate_descriptions": duplicate_descs,
        "thin_pages_under_300_words": thin_pages,
        "missing_h1_pages": missing_h1,
        "pages": pages,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: crawl_site.py <start_url> [max_pages]", file=sys.stderr)
        return 1
    max_pages = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    print(json.dumps(crawl_site(sys.argv[1], max_pages=max_pages), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
