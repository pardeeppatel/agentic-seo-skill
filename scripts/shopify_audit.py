#!/usr/bin/env python3
"""Audit public Shopify storefront SEO signals without requiring API keys."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


USER_AGENT = "Mozilla/5.0 (compatible; AgenticSEOSkill/1.0)"


def fetch_json(url: str, timeout: int = 12) -> tuple[int | None, Any]:
    """Fetch a public Shopify JSON endpoint."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.getcode(), json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, {"error": f"HTTP {exc.code}"}
    except Exception as exc:  # noqa: BLE001
        return None, {"error": str(exc)}


def fetch_text(url: str, timeout: int = 12) -> tuple[int | None, str]:
    """Fetch plain text from a URL."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.getcode(), resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception:  # noqa: BLE001
        return None, ""


def audit_shopify(base_url: str) -> dict[str, Any]:
    """Inspect Shopify products.json, collections.json, and robots.txt rules."""
    if not base_url.startswith(("http://", "https://")):
        base_url = "https://" + base_url
    parsed = urllib.parse.urlparse(base_url)
    root = f"{parsed.scheme}://{parsed.netloc}"

    prod_status, prod_data = fetch_json(f"{root}/products.json?limit=250")
    col_status, col_data = fetch_json(f"{root}/collections.json?limit=250")
    robots_status, robots_body = fetch_text(f"{root}/robots.txt")

    products = prod_data.get("products", []) if isinstance(prod_data, dict) else []
    collections = col_data.get("collections", []) if isinstance(col_data, dict) else []

    empty_desc_products = [
        p.get("handle") for p in products if not (p.get("body_html") or "").strip()
    ]
    missing_image_products = [
        p.get("handle") for p in products if not p.get("images")
    ]
    empty_desc_collections = [
        c.get("handle") for c in collections if not (c.get("description") or "").strip()
    ]

    return {
        "store_url": root,
        "products_endpoint_status": prod_status,
        "products_sampled": len(products),
        "products_missing_description": empty_desc_products[:25],
        "products_missing_images": missing_image_products[:25],
        "collections_endpoint_status": col_status,
        "collections_sampled": len(collections),
        "collections_missing_description": empty_desc_collections[:25],
        "robots_txt": {
            "status": robots_status,
            "blocks_cart_and_checkout": "/cart" in robots_body and "/checkout" in robots_body,
            "blocks_tag_filters": "/*+*" in robots_body or "filter." in robots_body,
        },
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: shopify_audit.py <store_url>", file=sys.stderr)
        return 1
    print(json.dumps(audit_shopify(sys.argv[1]), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
