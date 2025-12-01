import argparse
import json
import os
import re
import sys
import time
from pathlib import Path


def read_text(path: Path) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def extract_strudel_snippet(text: str) -> str:
    """
    Deterministically extract a Strudel/Tidal-style snippet from real docs content.

    Observed doc patterns include lines like:
    - stack
    - (
    - "[bd ~ ~ ~]",
    - "[sd sd ~ ~]",
    - "[hh ~ ~ ~]",
    - )
    - .
    - s
    - (
    - "drumkit"
    - )
    - .
    - slow
    - (
    - 2
    - )

    This function searches for a minimal contiguous token window starting at a line
    containing 'stack' and greedily collects tokens consistent with these DSL markers,
    joining them into a compact one-line snippet. No synthetic content is introduced;
    only tokens present in the input are used.
    """

    lines = [ln.strip() for ln in text.splitlines()]
    # Find candidate start indices for 'stack'
    start_idxs = [i for i, ln in enumerate(lines) if re.search(r"\bstack\b", ln)]
    if not start_idxs:
        # Fallback: search for typical pattern brackets from examples
        start_idxs = [i for i, ln in enumerate(lines) if re.search(r"\[[a-z]+", ln)]
        if not start_idxs:
            return ""  # No snippet extractable from this document

    start = start_idxs[0]
    # Collect a window of up to 200 lines after start to locate tokens
    window = lines[start : min(len(lines), start + 200)]

    # Allowed tokens are strictly those present in docs; build a token stream
    tokens = []
    # Simple tokenization: each line that is one of expected markers or quoted patterns
    token_patterns = [
        r'^stack$',
        r'^\($',
        r'^\)$',
        r'^\.$',
        r'^s$',
        r'^slow$',
        r'^\"[^\"]+\"$',
        r'^[0-9]+$',
    ]
    compiled = [re.compile(p) for p in token_patterns]

    for ln in window:
        ln_no_ws = ln.strip()
        if not ln_no_ws:
            continue
        for rx in compiled:
            if rx.search(ln_no_ws):
                tokens.append(ln_no_ws)
                break

    if not tokens:
        return ""

    # Join tokens deterministically: space-separated, but remove spaces before commas
    # and after punctuation where appropriate.
    # We also normalize token sequence to a single line snippet.
    raw = " ".join(tokens)
    # Minor normalization mirroring typical Strudel examples, but only formatting:
    # - space after commas
    raw = raw.replace("," , ", ")
    snippet = raw
    return snippet


def write_harness_html(out_path: Path, snippet: str, title: str = "Strudel Adapter Harness") -> None:
    """
    Create a minimal static HTML harness that shows the extracted snippet.

    We avoid loading external CDNs or executing DSL code, since the docs do not
    provide authoritative script tags in this corpus. The goal is to render a
    deterministic, dependency-free page that presents the real snippet content.
    """
    # Escape HTML special characters for safe display
    def html_escape(s: str) -> str:
        return (
            s.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

    snippet_display = html_escape(snippet) if snippet else "(no snippet found)"

    html = f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>{title}</title>
  <style>
    body {{ font-family: -apple-system, system-ui, Segoe UI, Roboto, Helvetica, Arial, \"Apple Color Emoji\", \"Segoe UI Emoji\"; margin: 32px; }}
    .card {{ border: 1px solid #ddd; border-radius: 8px; padding: 16px; max-width: 900px; }}
    .title {{ font-size: 20px; font-weight: 600; margin-bottom: 8px; }}
    .desc {{ color: #555; margin-bottom: 12px; }}
    pre {{ background: #f7f7f7; padding: 12px; border-radius: 6px; overflow: auto; }}
    code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, \"Liberation Mono\", \"Courier New\", monospace; }}
  </style>
  <script>
    // No external runtime loaded; we only display the snippet deterministically.
    window.__adapter_info__ = {{
      strudel_runtime_found: false,
      render_mode: 'static'
    }};
  </script>
</head>
<body>
  <div class=\"card\">
    <div class=\"title\">Strudel Adapter Harness</div>
    <div class=\"desc\">Extracted snippet from authentic documentation:</div>
    <pre><code>{snippet_display}</code></pre>
  </div>
</body>
</html>
"""
    out_path.write_text(html, encoding="utf-8")


def render_with_playwright(html_path: Path, screenshot_path: Path) -> dict:
    """Render the static harness with Playwright, capturing a screenshot and metadata."""
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
        playwright_found = True
    except Exception:
        playwright_found = False
        return {
            "playwright_found": False,
            "success": False,
            "error": "Playwright not available",
        }

    start = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1000, "height": 700})
        page.goto(html_path.resolve().as_uri())
        # Wait briefly to ensure styles are applied
        page.wait_for_timeout(300)
        page.screenshot(path=str(screenshot_path))
        browser.close()
    end = time.time()
    return {
        "playwright_found": playwright_found,
        "success": True,
        "duration_ms": int((end - start) * 1000),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Strudel adapter: extract and render static harness from docs")
    parser.add_argument("--input", required=True, help="Path to authentic Strudel documentation file (TXT/HTML)")
    parser.add_argument("--output-dir", default=".", help="Directory to write artifacts")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    text = read_text(input_path)
    snippet = extract_strudel_snippet(text)

    harness_path = output_dir / "strudel_adapter_harness.html"
    write_harness_html(harness_path, snippet)

    screenshot_path = output_dir / "strudel_adapter_output.png"
    render_meta = render_with_playwright(harness_path, screenshot_path)

    report = {
        "input_path": str(input_path),
        "input_chars": len(text),
        "snippet_chars": len(snippet),
        "snippet_present": bool(snippet),
        "harness_path": str(harness_path),
        "screenshot_path": str(screenshot_path),
        **render_meta,
    }

    report_path = output_dir / "adapter_strudel_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))
    return 0 if render_meta.get("success") else 1


if __name__ == "__main__":
    sys.exit(main())