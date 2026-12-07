#!/usr/bin/env python3
"""Query Google Search Console Search Analytics or URL Inspection API.

Authentication:
  - Set GSC_ACCESS_TOKEN (OAuth bearer token), OR
  - Set GOOGLE_APPLICATION_CREDENTIALS (service account JSON, requires google-auth).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


GSC_SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"


def get_bearer_token() -> str:
    """Resolve OAuth bearer token from env or service account credentials."""
    token = os.environ.get("GSC_ACCESS_TOKEN", "").strip()
    if token:
        return token

    creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "").strip()
    if creds_path and os.path.isfile(creds_path):
        try:
            import google.auth.transport.requests  # type: ignore[import-not-found]
            from google.oauth2 import service_account  # type: ignore[import-not-found]

            creds = service_account.Credentials.from_service_account_file(
                creds_path, scopes=[GSC_SCOPE]
            )
            creds.refresh(google.auth.transport.requests.Request())
            if creds.token:
                return str(creds.token)
        except ImportError as exc:
            raise RuntimeError(
                "Service account auth requires 'google-auth'. Install it or set GSC_ACCESS_TOKEN."
            ) from exc

    raise RuntimeError(
        "Missing credentials. Set GSC_ACCESS_TOKEN or GOOGLE_APPLICATION_CREDENTIALS."
    )


def post_json(url: str, payload: dict[str, Any], token: str) -> dict[str, Any]:
    """Send an authenticated POST JSON request."""
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return {"error": f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')}"}


def query_analytics(site_url: str, days: int = 28, row_limit: int = 25) -> dict[str, Any]:
    """Fetch top queries and pages for a Search Console property."""
    token = get_bearer_token()
    end_date = dt.date.today() - dt.timedelta(days=2)
    start_date = end_date - dt.timedelta(days=days)
    encoded_site = urllib.parse.quote(site_url, safe="")
    endpoint = f"https://www.googleapis.com/webmasters/v3/sites/{encoded_site}/searchAnalytics/query"

    payload = {
        "startDate": start_date.isoformat(),
        "endDate": end_date.isoformat(),
        "dimensions": ["query", "page"],
        "rowLimit": row_limit,
    }
    return post_json(endpoint, payload, token)


def inspect_url(site_url: str, inspection_url: str) -> dict[str, Any]:
    """Run Search Console URL Inspection API for a single page."""
    token = get_bearer_token()
    endpoint = "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect"
    return post_json(endpoint, {"inspectionUrl": inspection_url, "siteUrl": site_url}, token)


def main() -> int:
    if len(sys.argv) < 3:
        print(
            "Usage:\n"
            "  gsc_query.py analytics <site_url> [days]\n"
            "  gsc_query.py inspect <site_url> <page_url>",
            file=sys.stderr,
        )
        return 1

    mode = sys.argv[1]
    site_url = sys.argv[2]
    try:
        if mode == "analytics":
            days = int(sys.argv[3]) if len(sys.argv) > 3 else 28
            result = query_analytics(site_url, days=days)
        elif mode == "inspect" and len(sys.argv) >= 4:
            result = inspect_url(site_url, sys.argv[3])
        else:
            print("Invalid arguments.", file=sys.stderr)
            return 1
    except Exception as exc:  # noqa: BLE001
        result = {"error": str(exc)}

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
