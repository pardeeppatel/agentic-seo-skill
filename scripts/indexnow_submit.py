#!/usr/bin/env python3
"""Verify IndexNow key files and submit URLs to the IndexNow API."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any


INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
USER_AGENT = "Mozilla/5.0 (compatible; AgenticSEOSkill/1.0)"


def verify_key_file(host: str, key: str, key_location: str | None = None) -> dict[str, Any]:
    """Check that the IndexNow key .txt file is live and matches the key."""
    target = key_location or f"https://{host}/{key}.txt"
    req = urllib.request.Request(target, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            body = resp.read().decode("utf-8", errors="replace").strip()
            return {
                "key_location": target,
                "status": resp.getcode(),
                "matches_key": body == key,
            }
    except urllib.error.HTTPError as exc:
        return {"key_location": target, "status": exc.code, "matches_key": False}
    except Exception as exc:  # noqa: BLE001
        return {"key_location": target, "status": None, "matches_key": False, "error": str(exc)}


def extract_sitemap_urls(sitemap_url: str, limit: int = 100) -> list[str]:
    """Fetch an XML sitemap and return up to `limit` <loc> URLs."""
    req = urllib.request.Request(sitemap_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml_text = resp.read().decode("utf-8", errors="replace")
    root = ET.fromstring(xml_text)
    urls: list[str] = []
    for elem in root.iter():
        if elem.tag.endswith("loc") and elem.text:
            urls.append(elem.text.strip())
            if len(urls) >= limit:
                break
    return urls


def submit_urls(
    host: str,
    key: str,
    url_list: list[str],
    key_location: str | None = None,
) -> dict[str, Any]:
    """Submit a batch of URLs to IndexNow."""
    payload = {
        "host": host,
        "key": key,
        "keyLocation": key_location or f"https://{host}/{key}.txt",
        "urlList": url_list[:10000],
    }
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return {
                "status": resp.getcode(),
                "submitted_count": len(payload["urlList"]),
                "host": host,
                "accepted": resp.getcode() in (200, 202),
            }
    except urllib.error.HTTPError as exc:
        return {
            "status": exc.code,
            "accepted": False,
            "error": exc.read().decode("utf-8", errors="replace"),
        }
    except Exception as exc:  # noqa: BLE001
        return {"status": None, "accepted": False, "error": str(exc)}


def main() -> int:
    if len(sys.argv) < 3:
        print(
            "Usage:\n"
            "  indexnow_submit.py verify <host> [key]\n"
            "  indexnow_submit.py submit <host> <url1> [url2 ...]\n"
            "  indexnow_submit.py submit-sitemap <host> <sitemap_url> [limit]\n"
            "Env: INDEXNOW_KEY (required if key not passed for verify)",
            file=sys.stderr,
        )
        return 1

    cmd = sys.argv[1]
    host = urllib.parse.urlparse(
        sys.argv[2] if "://" in sys.argv[2] else f"https://{sys.argv[2]}"
    ).netloc
    key = os.environ.get("INDEXNOW_KEY", "").strip()

    if cmd == "verify":
        key = sys.argv[3] if len(sys.argv) > 3 else key
        if not key:
            print(json.dumps({"error": "Missing INDEXNOW_KEY or [key] argument."}, indent=2))
            return 1
        print(json.dumps(verify_key_file(host, key), indent=2))
        return 0

    if not key:
        print(json.dumps({"error": "Missing INDEXNOW_KEY environment variable."}, indent=2))
        return 1

    if cmd == "submit":
        urls = sys.argv[3:]
        if not urls:
            print(json.dumps({"error": "Provide at least one URL to submit."}, indent=2))
            return 1
        print(json.dumps(submit_urls(host, key, urls), indent=2))
        return 0

    if cmd == "submit-sitemap" and len(sys.argv) >= 4:
        limit = int(sys.argv[4]) if len(sys.argv) > 4 else 100
        try:
            urls = extract_sitemap_urls(sys.argv[3], limit=limit)
            result = submit_urls(host, key, urls)
        except Exception as exc:  # noqa: BLE001
            result = {"error": str(exc)}
        print(json.dumps(result, indent=2))
        return 0

    print("Invalid command or arguments.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
