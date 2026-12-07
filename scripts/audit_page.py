#!/usr/bin/env python3
"""Fetch a web page and output a structured on-page, technical, and schema SEO report as JSON."""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Any


USER_AGENT = "Mozilla/5.0 (compatible; AgenticSEOSkill/1.0)"


class PageAuditParser(HTMLParser):
    """Lightweight HTML parser for on-page SEO and JSON-LD extraction."""

    def __init__(self, base_url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.base_host = urllib.parse.urlparse(base_url).netloc.lower()

        self.in_title = False
        self.title_parts: list[str] = []
        self.meta_description: str | None = None
        self.meta_robots: str | None = None
        self.canonical: str | None = None
        self.viewport: str | None = None
        self.lang: str | None = None
        self.hreflangs: list[dict[str, str]] = []
        self.og_tags: dict[str, str] = {}
        self.twitter_tags: dict[str, str] = {}

        self.current_heading: str | None = None
        self.heading_parts: list[str] = []
        self.headings: dict[str, list[str]] = {"h1": [], "h2": [], "h3": []}

        self.in_script_ld = False
        self.ld_parts: list[str] = []
        self.json_ld_raw: list[str] = []

        self.skip_depth = 0
        self.text_parts: list[str] = []

        self.images_total = 0
        self.images_missing_alt = 0
        self.internal_links = 0
        self.external_links = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if tag == "html" and "lang" in attr_map:
            self.lang = attr_map["lang"]
        elif tag == "title":
            self.in_title = True
        elif tag in ("script", "style", "noscript"):
            if tag == "script" and attr_map.get("type", "").lower() == "application/ld+json":
                self.in_script_ld = True
                self.ld_parts = []
            self.skip_depth += 1
        elif tag == "meta":
            name = attr_map.get("name", "").lower()
            prop = attr_map.get("property", "").lower()
            content = attr_map.get("content", "")
            if name == "description":
                self.meta_description = content
            elif name == "robots":
                self.meta_robots = content
            elif name == "viewport":
                self.viewport = content
            elif prop.startswith("og:"):
                self.og_tags[prop] = content
            elif name.startswith("twitter:"):
                self.twitter_tags[name] = content
        elif tag == "link":
            rel = attr_map.get("rel", "").lower().split()
            href = attr_map.get("href", "")
            if "canonical" in rel and href:
                self.canonical = href
            if "alternate" in rel and "hreflang" in attr_map and href:
                self.hreflangs.append({"hreflang": attr_map["hreflang"], "href": href})
        elif tag in ("h1", "h2", "h3"):
            self.current_heading = tag
            self.heading_parts = []
        elif tag == "img":
            self.images_total += 1
            if not attr_map.get("alt", "").strip():
                self.images_missing_alt += 1
        elif tag == "a":
            href = attr_map.get("href", "").strip()
            if href and not href.startswith(("#", "mailto:", "tel:", "javascript:")):
                resolved = urllib.parse.urljoin(self.base_url, href)
                host = urllib.parse.urlparse(resolved).netloc.lower()
                if host == self.base_host:
                    self.internal_links += 1
                elif host:
                    self.external_links += 1

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self.in_title = False
        elif tag in ("script", "style", "noscript"):
            if tag == "script" and self.in_script_ld:
                self.json_ld_raw.append("".join(self.ld_parts).strip())
                self.in_script_ld = False
            self.skip_depth = max(0, self.skip_depth - 1)
        elif tag == self.current_heading:
            text = " ".join("".join(self.heading_parts).split())
            if text:
                self.headings[tag].append(text)
            self.current_heading = None

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_script_ld:
            self.ld_parts.append(data)
        if self.current_heading:
            self.heading_parts.append(data)
        if self.skip_depth == 0:
            self.text_parts.append(data)


def parse_schemas(raw_blocks: list[str]) -> list[dict[str, Any]]:
    """Parse and validate JSON-LD blocks."""
    results: list[dict[str, Any]] = []
    for raw in raw_blocks:
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
            items = parsed if isinstance(parsed, list) else [parsed]
            types: list[str] = []
            for item in items:
                if isinstance(item, dict):
                    if "@graph" in item and isinstance(item["@graph"], list):
                        for node in item["@graph"]:
                            if isinstance(node, dict) and "@type" in node:
                                types.append(str(node["@type"]))
                    elif "@type" in item:
                        types.append(str(item["@type"]))
            results.append({"valid_json": True, "types": types})
        except json.JSONDecodeError as exc:
            results.append({"valid_json": False, "error": str(exc)})
    return results


def audit_url(url: str, timeout: int = 15) -> dict[str, Any]:
    """Fetch URL and return structured SEO audit metrics."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.getcode()
            final_url = resp.geturl()
            headers = {k.lower(): v for k, v in resp.headers.items()}
            raw_bytes = resp.read()
            charset = resp.headers.get_content_charset() or "utf-8"
            html = raw_bytes.decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        return {"url": url, "error": f"HTTP {exc.code}: {exc.reason}", "status": exc.code}
    except Exception as exc:  # noqa: BLE001
        return {"url": url, "error": str(exc)}

    parser = PageAuditParser(final_url)
    parser.feed(html)

    title = " ".join("".join(parser.title_parts).split())
    desc = " ".join((parser.meta_description or "").split())
    words = re.findall(r"\b\w+\b", " ".join(parser.text_parts))

    return {
        "requested_url": url,
        "final_url": final_url,
        "status": status,
        "redirected": url.rstrip("/") != final_url.rstrip("/"),
        "html_bytes": len(raw_bytes),
        "lang": parser.lang,
        "title": {"text": title, "length": len(title)},
        "meta_description": {"text": desc, "length": len(desc)},
        "canonical": parser.canonical,
        "meta_robots": parser.meta_robots,
        "x_robots_tag": headers.get("x-robots-tag"),
        "viewport": parser.viewport,
        "word_count": len(words),
        "headings": {
            "h1_count": len(parser.headings["h1"]),
            "h1": parser.headings["h1"][:5],
            "h2_count": len(parser.headings["h2"]),
            "h2": parser.headings["h2"][:15],
            "h3_count": len(parser.headings["h3"]),
        },
        "images": {
            "total": parser.images_total,
            "missing_alt": parser.images_missing_alt,
        },
        "links": {
            "internal": parser.internal_links,
            "external": parser.external_links,
        },
        "hreflang_count": len(parser.hreflangs),
        "open_graph_keys": sorted(parser.og_tags.keys()),
        "twitter_keys": sorted(parser.twitter_tags.keys()),
        "json_ld": parse_schemas(parser.json_ld_raw),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: audit_page.py <url>", file=sys.stderr)
        return 1
    report = audit_url(sys.argv[1])
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
