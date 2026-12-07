#!/usr/bin/env python3
"""Inspect robots.txt (including AI bot rules), sitemap.xml, and llms.txt for a domain."""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any


USER_AGENT = "Mozilla/5.0 (compatible; AgenticSEOSkill/1.0)"
AI_BOTS = [
    "GPTBot",
    "OAI-SearchBot",
    "ChatGPT-User",
    "ClaudeBot",
    "Claude-Web",
    "PerplexityBot",
    "Perplexity-User",
    "Google-Extended",
    "Applebot-Extended",
]


def fetch_text(url: str, timeout: int = 12) -> tuple[int | None, str, str | None]:
    """Fetch a URL and return (status_code, text_body, error)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.getcode(), resp.read().decode(charset, errors="replace"), None
    except urllib.error.HTTPError as exc:
        return exc.code, "", f"HTTP {exc.code}: {exc.reason}"
    except Exception as exc:  # noqa: BLE001
        return None, "", str(exc)


def analyze_robots(base_url: str) -> dict[str, Any]:
    """Check robots.txt presence, declared sitemaps, and AI crawler directives."""
    status, body, err = fetch_text(urllib.parse.urljoin(base_url, "/robots.txt"))
    if status != 200:
        return {"status": status, "present": False, "error": err}

    sitemaps = re.findall(r"(?im)^Sitemap:\s*(\S+)", body)
    ai_mentions: dict[str, list[str]] = {}
    current_agents: list[str] = []

    for raw_line in body.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if line.lower().startswith("user-agent:"):
            agent = line.split(":", 1)[1].strip()
            current_agents = [agent] if not current_agents else current_agents + [agent]
        elif line.lower().startswith(("disallow:", "allow:")):
            for bot in AI_BOTS:
                if any(a.lower() == bot.lower() for a in current_agents):
                    ai_mentions.setdefault(bot, []).append(line)
        else:
            current_agents = []

    return {
        "status": status,
        "present": True,
        "sitemaps_declared": sitemaps,
        "ai_crawler_rules": ai_mentions,
        "line_count": len(body.splitlines()),
    }


def analyze_sitemap(base_url: str, declared: list[str]) -> dict[str, Any]:
    """Validate XML sitemap and count URLs or child sitemaps."""
    target = declared[0] if declared else urllib.parse.urljoin(base_url, "/sitemap.xml")
    status, body, err = fetch_text(target)
    if status != 200:
        return {"url": target, "status": status, "valid_xml": False, "error": err}

    try:
        root = ET.fromstring(body)
        tag = root.tag.split("}")[-1]
        children = list(root)
        return {
            "url": target,
            "status": status,
            "valid_xml": True,
            "root_type": tag,
            "entry_count": len(children),
        }
    except ET.ParseError as exc:
        return {"url": target, "status": status, "valid_xml": False, "error": str(exc)}


def analyze_llms_txt(base_url: str) -> dict[str, Any]:
    """Check /llms.txt presence and basic Markdown structure."""
    status, body, err = fetch_text(urllib.parse.urljoin(base_url, "/llms.txt"))
    if status != 200:
        return {"status": status, "present": False, "error": err}

    lines = [line.strip() for line in body.splitlines() if line.strip()]
    has_h1 = any(line.startswith("# ") for line in lines)
    link_count = sum(1 for line in lines if "](" in line)
    return {
        "status": status,
        "present": True,
        "has_h1_title": has_h1,
        "markdown_links": link_count,
        "line_count": len(lines),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: audit_site_files.py <base_url>", file=sys.stderr)
        return 1

    raw = sys.argv[1].strip()
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    parsed = urllib.parse.urlparse(raw)
    base_url = f"{parsed.scheme}://{parsed.netloc}"

    robots = analyze_robots(base_url)
    sitemap = analyze_sitemap(base_url, robots.get("sitemaps_declared", []))
    llms = analyze_llms_txt(base_url)

    print(
        json.dumps(
            {
                "base_url": base_url,
                "robots_txt": robots,
                "sitemap_xml": sitemap,
                "llms_txt": llms,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
