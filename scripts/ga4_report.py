#!/usr/bin/env python3
"""Query Google Analytics 4 (GA4) Data API for organic landing page performance.

Authentication:
  - Set GA4_PROPERTY_ID (numeric property ID)
  - Set GA4_ACCESS_TOKEN (OAuth bearer token) OR GOOGLE_APPLICATION_CREDENTIALS.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any


GA4_SCOPE = "https://www.googleapis.com/auth/analytics.readonly"


def get_bearer_token() -> str:
    """Resolve OAuth bearer token from env or service account credentials."""
    token = os.environ.get("GA4_ACCESS_TOKEN", "").strip()
    if token:
        return token

    creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "").strip()
    if creds_path and os.path.isfile(creds_path):
        try:
            import google.auth.transport.requests  # type: ignore[import-not-found]
            from google.oauth2 import service_account  # type: ignore[import-not-found]

            creds = service_account.Credentials.from_service_account_file(
                creds_path, scopes=[GA4_SCOPE]
            )
            creds.refresh(google.auth.transport.requests.Request())
            if creds.token:
                return str(creds.token)
        except ImportError as exc:
            raise RuntimeError(
                "Service account auth requires 'google-auth'. Install it or set GA4_ACCESS_TOKEN."
            ) from exc

    raise RuntimeError(
        "Missing credentials. Set GA4_ACCESS_TOKEN or GOOGLE_APPLICATION_CREDENTIALS."
    )


def run_organic_report(property_id: str, days: int = 28, limit: int = 25) -> dict[str, Any]:
    """Fetch top organic search landing pages from GA4 Data API v1beta."""
    token = get_bearer_token()
    endpoint = f"https://analyticsdata.googleapis.com/v1beta/properties/{property_id}:runReport"
    payload = {
        "dateRanges": [{"startDate": f"{days}daysAgo", "endDate": "today"}],
        "dimensions": [{"name": "landingPagePlusQueryString"}],
        "metrics": [
            {"name": "sessions"},
            {"name": "engagedSessions"},
            {"name": "engagementRate"},
            {"name": "conversions"},
        ],
        "dimensionFilter": {
            "filter": {
                "fieldName": "sessionDefaultChannelGroup",
                "stringFilter": {"value": "Organic Search"},
            }
        },
        "limit": limit,
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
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


def main() -> int:
    property_id = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GA4_PROPERTY_ID", "").strip()
    if not property_id:
        print("Usage: ga4_report.py <property_id> [days]", file=sys.stderr)
        return 1

    days = int(sys.argv[2]) if len(sys.argv) > 2 else 28
    try:
        result = run_organic_report(property_id, days=days)
    except Exception as exc:  # noqa: BLE001
        result = {"error": str(exc)}

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
