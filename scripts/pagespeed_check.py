#!/usr/bin/env python3
"""Query Google PageSpeed Insights v5 API for Core Web Vitals and Lighthouse scores.

Works without an API key for low-volume checks, or uses PAGESPEED_API_KEY if set.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


PSI_ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"


def run_psi(url: str, strategy: str = "mobile", timeout: int = 45) -> dict[str, Any]:
    """Fetch PageSpeed Insights metrics for mobile or desktop."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    params: list[tuple[str, str]] = [
        ("url", url),
        ("strategy", strategy),
        ("category", "performance"),
        ("category", "seo"),
        ("category", "accessibility"),
        ("category", "best-practices"),
    ]
    api_key = os.environ.get("PAGESPEED_API_KEY", "").strip()
    if api_key:
        params.append(("key", api_key))

    query = urllib.parse.urlencode(params)
    req = urllib.request.Request(f"{PSI_ENDPOINT}?{query}")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return {"url": url, "strategy": strategy, "error": f"HTTP {exc.code}: {body[:300]}"}
    except Exception as exc:  # noqa: BLE001
        return {"url": url, "strategy": strategy, "error": str(exc)}

    lighthouse = data.get("lighthouseResult", {})
    categories = lighthouse.get("categories", {})
    audits = lighthouse.get("audits", {})
    crux = data.get("loadingExperience", {}).get("metrics", {})

    scores = {
        k: round(v["score"] * 100)
        for k, v in categories.items()
        if isinstance(v, dict) and v.get("score") is not None
    }

    lab_metrics = {
        "lcp": audits.get("largest-contentful-paint", {}).get("displayValue"),
        "cls": audits.get("cumulative-layout-shift", {}).get("displayValue"),
        "tbt": audits.get("total-blocking-time", {}).get("displayValue"),
        "fcp": audits.get("first-contentful-paint", {}).get("displayValue"),
        "speed_index": audits.get("speed-index", {}).get("displayValue"),
    }

    field_crux = {
        "lcp_p75_ms": crux.get("LARGEST_CONTENTFUL_PAINT_MS", {}).get("percentile"),
        "inp_p75_ms": crux.get("INTERACTION_TO_NEXT_PAINT", {}).get("percentile"),
        "cls_p75": crux.get("CUMULATIVE_LAYOUT_SHIFT_SCORE", {}).get("percentile"),
        "overall_category": data.get("loadingExperience", {}).get("overall_category"),
    }

    return {
        "url": url,
        "strategy": strategy,
        "lighthouse_scores": scores,
        "lab_metrics": lab_metrics,
        "field_crux": field_crux,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: pagespeed_check.py <url> [mobile|desktop]", file=sys.stderr)
        return 1
    strategy = sys.argv[2] if len(sys.argv) > 2 else "mobile"
    print(json.dumps(run_psi(sys.argv[1], strategy=strategy), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
