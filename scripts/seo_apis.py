#!/usr/bin/env python3
"""Optional DataForSEO and Moz API connectors using Python stdlib.

Environment variables:
  - DataForSEO: DATAFORSEO_LOGIN, DATAFORSEO_PASSWORD
  - Moz: MOZ_API_TOKEN
"""

from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any


def post_json(url: str, payload: Any, headers: dict[str, str]) -> dict[str, Any]:
    """Send a JSON POST request and return parsed JSON."""
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return {"error": f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')}"}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def dataforseo_serp(keyword: str, location_code: int = 2840, language_code: str = "en") -> dict[str, Any]:
    """Query DataForSEO Google Organic Live SERP API."""
    login = os.environ.get("DATAFORSEO_LOGIN", "").strip()
    password = os.environ.get("DATAFORSEO_PASSWORD", "").strip()
    if not login or not password:
        return {"error": "Missing DATAFORSEO_LOGIN or DATAFORSEO_PASSWORD."}

    creds = base64.b64encode(f"{login}:{password}".encode("utf-8")).decode("ascii")
    payload = [
        {
            "keyword": keyword,
            "location_code": location_code,
            "language_code": language_code,
            "depth": 10,
        }
    ]
    return post_json(
        "https://api.dataforseo.com/v3/serp/google/organic/live/advanced",
        payload,
        {"Authorization": f"Basic {creds}"},
    )


def moz_url_metrics(target_url: str) -> dict[str, Any]:
    """Query Moz Links v2 URL Metrics API (DA, PA, linking domains)."""
    token = os.environ.get("MOZ_API_TOKEN", "").strip()
    if not token:
        return {"error": "Missing MOZ_API_TOKEN."}

    return post_json(
        "https://lsapi.seomoz.com/v2/url_metrics",
        {"targets": [target_url]},
        {"x-moz-token": token},
    )


def main() -> int:
    if len(sys.argv) < 3:
        print(
            "Usage:\n"
            "  seo_apis.py dataforseo-serp <keyword>\n"
            "  seo_apis.py moz-metrics <url>",
            file=sys.stderr,
        )
        return 1

    cmd = sys.argv[1]
    arg = sys.argv[2]
    if cmd == "dataforseo-serp":
        result = dataforseo_serp(arg)
    elif cmd == "moz-metrics":
        result = moz_url_metrics(arg)
    else:
        print("Unknown command.", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
