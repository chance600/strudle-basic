#!/usr/bin/env python3
"""
Crawl Strudel documentation pages (#doc-0 .. #doc-N) and save raw HTML and cleaned text.

Usage:
  python scripts/crawl_strudel.py --start 0 --end 193 --out data/raw/strudel_docs [--dynamic] [--wait-ms 2000]

Notes:
- Preserves provenance metadata.
- Supports dynamic rendering with Playwright to capture JS-rendered content.
"""

import argparse
import os
import time
from dataclasses import dataclass, asdict
from typing import Optional

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

# Optional dynamic rendering via Playwright
try:
    from playwright.sync_api import sync_playwright  # type: ignore
    PLAYWRIGHT_AVAILABLE = True
except Exception:
    PLAYWRIGHT_AVAILABLE = False


BASE_URL = "https://urswilke.github.io/strudel/"


@dataclass
class DocMeta:
    url: str
    doc_id: int
    timestamp: float
    status: int


def fetch_doc(doc_id: int) -> tuple[Optional[str], DocMeta]:
    url = f"{BASE_URL}#doc-{doc_id}"
    ts = time.time()
    try:
        resp = requests.get(url, timeout=20)
        status = resp.status_code
        html = resp.text if resp.ok else None
        return html, DocMeta(url=url, doc_id=doc_id, timestamp=ts, status=status)
    except requests.RequestException:
        return None, DocMeta(url=url, doc_id=doc_id, timestamp=ts, status=-1)


def fetch_doc_dynamic(doc_id: int, wait_ms: int = 2000) -> tuple[Optional[str], DocMeta]:
    """Render the page with Playwright to capture hydrated DOM content."""
    url = f"{BASE_URL}#doc-{doc_id}"
    ts = time.time()
    if not PLAYWRIGHT_AVAILABLE:
        return None, DocMeta(url=url, doc_id=doc_id, timestamp=ts, status=-2)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(java_script_enabled=True)
            page = context.new_page()
            page.goto(url, wait_until="domcontentloaded")
            # Give the client-side router time to render the doc section
            page.wait_for_timeout(wait_ms)
            # Try to ensure code blocks rendered
            # If specific selectors exist, waiting for them would be better; keep generic for now
            html = page.content()
            browser.close()
            return html, DocMeta(url=url, doc_id=doc_id, timestamp=ts, status=200)
    except Exception:
        return None, DocMeta(url=url, doc_id=doc_id, timestamp=ts, status=-3)


def clean_html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    # Prefer preserving code blocks and relevant sections
    # Heuristics for Strudel docs (Astro/React)
    # - capture <pre>/<code> blocks
    # - capture elements with role="code" or data-language markers
    texts = []
    for block in soup.find_all(["pre", "code"]):
        texts.append(block.get_text("\n"))
    # Some pages may render examples into <textarea> or custom components; include these as fallback
    for block in soup.find_all(["textarea"]):
        txt = block.get_text("\n").strip()
        if txt:
            texts.append(txt)
    body_text = soup.get_text("\n")
    return "\n\n".join([body_text, "\n\nCODE_BLOCKS:\n", "\n\n".join(texts)])


def save_outputs(out_dir: str, doc_id: int, html: Optional[str], meta: DocMeta) -> None:
    os.makedirs(out_dir, exist_ok=True)
    meta_dir = os.path.join(out_dir, "meta")
    os.makedirs(meta_dir, exist_ok=True)

    # Save metadata
    meta_path = os.path.join(meta_dir, f"doc_{doc_id}.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        import json
        json.dump(asdict(meta), f, indent=2)

    if html:
        # Save raw HTML
        html_path = os.path.join(out_dir, f"doc_{doc_id}.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)

        # Save cleaned text
        text_path = os.path.join(out_dir, f"doc_{doc_id}.txt")
        cleaned = clean_html_to_text(html)
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(cleaned)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, required=True)
    parser.add_argument("--out", type=str, default="data/raw/strudel_docs")
    parser.add_argument("--dynamic", action="store_true", help="Use Playwright to render JS content")
    parser.add_argument("--wait-ms", type=int, default=2000, help="Wait time after navigation when using dynamic mode")
    args = parser.parse_args()

    for doc_id in tqdm(range(args.start, args.end + 1)):
        if args.dynamic:
            html, meta = fetch_doc_dynamic(doc_id, wait_ms=args.wait_ms)
            # Fallback to static if dynamic fails
            if html is None:
                html, meta = fetch_doc(doc_id)
        else:
            html, meta = fetch_doc(doc_id)
        save_outputs(args.out, doc_id, html, meta)


if __name__ == "__main__":
    main()