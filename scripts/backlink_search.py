#!/usr/bin/env python3
"""Backlink discovery, live link verification, and optional API backlink lookup.

Modes:
  - mentions <domain>         : Free public web mention search (Hacker News + GitHub)
  - verify <target_domain> <ref_url1> [...] : Verify live backlinks, anchor text & rel attributes
  - api <target_url>          : Query DataForSEO Backlinks or Moz Links API if keys are set
"""

from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Any


USER_AGENT = "Mozilla/5.0 (compatible; AgenticSEOSkill/1.0)"


class LinkExtractor(HTMLParser):
    """Extract all outbound links pointing to a target domain."""

    def __init__(self, target_domain: str) -> None:
        super().__init__(convert_charrefs=True)
        self.target_domain = target_domain.lower().lstrip("www.")
        self.current_href: str | None = None
        self.current_rel: list[str] = []
        self.anchor_parts: list[str] = []
        self.matches: list[dict[str, Any]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "a":
            attr_map = {k.lower(): (v or "") for k, v in attrs}
            href = attr_map.get("href", "").strip()
            host = urllib.parse.urlparse(href).netloc.lower().lstrip("www.")
            if host == self.target_domain or host.endswith("." + self.target_domain):
                self.current_href = href
                self.current_rel = attr_map.get("rel", "").lower().split()
                self.anchor_parts = []

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self.current_href is not None:
            anchor = " ".join("".join(self.anchor_parts).split())
            self.matches.append(
                {
                    "href": self.current_href,
                    "anchor_text": anchor,
                    "rel": self.current_rel,
                    "dofollow": not any(
                        r in self.current_rel for r in ("nofollow", "sponsored", "ugc")
                    ),
                }
            )
            self.current_href = None

    def handle_data(self, data: str) -> None:
        if self.current_href is not None:
            self.anchor_parts.append(data)


def fetch_json(url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
    """GET a JSON endpoint."""
    req = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, **(headers or {})}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return {"error": f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')[:300]}"}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def search_public_mentions(domain: str) -> dict[str, Any]:
    """Find free public mentions/links via Hacker News Algolia and GitHub Search APIs."""
    clean_domain = urllib.parse.urlparse(
        domain if "://" in domain else f"https://{domain}"
    ).netloc.lower().lstrip("www.")

    hn_url = (
        "https://hn.algolia.com/api/v1/search?"
        + urllib.parse.urlencode({"query": clean_domain, "hitsPerPage": 15})
    )
    hn_data = fetch_json(hn_url)
    hn_hits = [
        {
            "title": h.get("title") or h.get("story_title"),
            "url": h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}",
            "points": h.get("points"),
            "created_at": h.get("created_at"),
        }
        for h in hn_data.get("hits", [])
        if isinstance(h, dict)
    ]

    gh_url = (
        "https://api.github.com/search/repositories?"
        + urllib.parse.urlencode({"q": clean_domain, "per_page": 10})
    )
    gh_data = fetch_json(gh_url, headers={"Accept": "application/vnd.github+json"})
    gh_items = [
        {
            "repo": r.get("full_name"),
            "url": r.get("html_url"),
            "stars": r.get("stargazers_count"),
            "homepage": r.get("homepage"),
        }
        for r in gh_data.get("items", [])
        if isinstance(r, dict)
    ]

    return {
        "domain": clean_domain,
        "hacker_news_mentions": hn_hits,
        "github_repo_mentions": gh_items,
    }


def verify_backlinks(target_domain: str, referring_urls: list[str]) -> dict[str, Any]:
    """Verify whether referring URLs contain live links to target_domain."""
    results: list[dict[str, Any]] = []
    for ref_url in referring_urls:
        req = urllib.request.Request(ref_url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                status = resp.getcode()
                charset = resp.headers.get_content_charset() or "utf-8"
                html = resp.read().decode(charset, errors="replace")
            extractor = LinkExtractor(target_domain)
            extractor.feed(html)
            results.append(
                {
                    "referring_url": ref_url,
                    "status": status,
                    "link_found": len(extractor.matches) > 0,
                    "links": extractor.matches,
                }
            )
        except urllib.error.HTTPError as exc:
            results.append({"referring_url": ref_url, "status": exc.code, "link_found": False})
        except Exception as exc:  # noqa: BLE001
            results.append(
                {"referring_url": ref_url, "status": None, "link_found": False, "error": str(exc)}
            )
    return {"target_domain": target_domain, "checked": len(results), "results": results}


def query_backlink_apis(target_url: str) -> dict[str, Any]:
    """Query DataForSEO Backlinks API or Moz Links API if credentials exist."""
    login = os.environ.get("DATAFORSEO_LOGIN", "").strip()
    password = os.environ.get("DATAFORSEO_PASSWORD", "").strip()
    if login and password:
        creds = base64.b64encode(f"{login}:{password}".encode("utf-8")).decode("ascii")
        req = urllib.request.Request(
            "https://api.dataforseo.com/v3/backlinks/backlinks/live",
            data=json.dumps([{"target": target_url, "limit": 25}]).encode("utf-8"),
            headers={
                "Authorization": f"Basic {creds}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                return {"provider": "dataforseo", "data": json.loads(resp.read().decode("utf-8"))}
        except urllib.error.HTTPError as exc:
            return {"provider": "dataforseo", "error": f"HTTP {exc.code}"}

    moz_token = os.environ.get("MOZ_API_TOKEN", "").strip()
    if moz_token:
        req = urllib.request.Request(
            "https://lsapi.seomoz.com/v2/links",
            data=json.dumps({"target": target_url, "limit": 25}).encode("utf-8"),
            headers={"x-moz-token": moz_token, "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                return {"provider": "moz", "data": json.loads(resp.read().decode("utf-8"))}
        except urllib.error.HTTPError as exc:
            return {"provider": "moz", "error": f"HTTP {exc.code}"}

    return {
        "error": (
            "No backlink API credentials set. Configure DATAFORSEO_LOGIN/DATAFORSEO_PASSWORD "
            "or MOZ_API_TOKEN, or use 'mentions' / 'verify' modes for keyless checks."
        )
    }


def main() -> int:
    if len(sys.argv) < 3:
        print(
            "Usage:\n"
            "  backlink_search.py mentions <domain>\n"
            "  backlink_search.py verify <target_domain> <ref_url1> [ref_url2 ...]\n"
            "  backlink_search.py api <target_url>",
            file=sys.stderr,
        )
        return 1

    cmd = sys.argv[1]
    if cmd == "mentions":
        result = search_public_mentions(sys.argv[2])
    elif cmd == "verify" and len(sys.argv) >= 4:
        result = verify_backlinks(sys.argv[2], sys.argv[3:])
    elif cmd == "api":
        result = query_backlink_apis(sys.argv[2])
    else:
        print("Invalid arguments.", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
