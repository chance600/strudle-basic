#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import time


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def extract_hydra_code_with_source(doc_text: str) -> tuple[str, str]:
    """
    Extract a real Hydra snippet from doc text and report its source.
    Order:
      1) Explicit originalCode assignments found in docs (source: originalCode)
      2) <code> and <pre> blocks with recognizable Hydra calls (source: code_block|pre_block)
      3) Fallback: hydra chain ending with .out(...) (source: chain_out)
    Returns: (code, source)
    """
    # 1) Explicit originalCode assignments
    patterns = [
        r"originalCode\s*=\s*`([^`]+)`",
        r"originalCode\s*=\s*\"([^\"]+)\"",
        r"originalCode\s*=\s*'([^']+)'",
    ]
    for pat in patterns:
        m = re.search(pat, doc_text, flags=re.MULTILINE | re.DOTALL)
        if m:
            code = m.group(1).strip()
            if code:
                return code, "originalCode"

    # helper: minimal HTML unescape for blocks
    def html_unescape(s: str) -> str:
        return (
            s.replace("&lt;", "<")
             .replace("&gt;", ">")
             .replace("&amp;", "&")
        )

    hydra_calls = r"(osc|shape|noise|voronoi|src|solid|gradient|kaleid|rotate|scale|color|saturate|luma|mult|add|blend|out)\s*\("

    # 2a) HTML <code> blocks with Hydra calls
    code_blocks = re.findall(r"<code[^>]*>(.*?)</code>", doc_text, flags=re.DOTALL | re.IGNORECASE)
    candidates = []
    for blk in code_blocks:
        snippet = html_unescape(blk).strip()
        if re.search(hydra_calls, snippet):
            candidates.append((snippet, "code_block"))
    # 2b) HTML <pre> blocks with Hydra calls
    pre_blocks = re.findall(r"<pre[^>]*>(.*?)</pre>", doc_text, flags=re.DOTALL | re.IGNORECASE)
    for blk in pre_blocks:
        snippet = html_unescape(blk).strip()
        if re.search(hydra_calls, snippet):
            candidates.append((snippet, "pre_block"))
    if candidates:
        # choose the longest candidate (often the most complete example)
        longest = max(candidates, key=lambda x: len(x[0]))
        return longest

    # 3) Fallback: find a hydra chain ending with .out(...)
    m = re.search(r"([a-zA-Z0-9_]+\([^\)]*\)(?:\.[a-zA-Z0-9_]+\([^\)]*\))*\.out\([^\)]*\))", doc_text)
    if m:
        return m.group(1), "chain_out"
    return "", ""

def extract_hydra_code(doc_text: str) -> str:
    # Backwards-compatible wrapper used in some contexts
    code, _src = extract_hydra_code_with_source(doc_text)
    return code


def write_harness_html(code: str, static: bool = False, output_path: str = None) -> str:
    """
    Write a minimal HTML harness.
    - When static=True: do NOT load external CDNs; show code in <pre> for deterministic, offline render.
    - When static=False: include hydra-synth from unpkg CDN and attempt to run the doc-derived code.
    """
    if static:
        # Offline, privacy-preserving static harness (no network/CDN)
        def html_escape(s: str) -> str:
            return (
                s.replace("&", "&amp;")
                 .replace("<", "&lt;")
                 .replace(">", "&gt;")
            )
        code_display = html_escape(code) if code else "(no code)"
        html = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset=\"utf-8\" />
  <title>Hydra Adapter (Static)</title>
  <style>
    body {{ font-family: -apple-system, system-ui, Segoe UI, Roboto, Helvetica, Arial, \"Apple Color Emoji\", \"Segoe UI Emoji\"; margin: 32px; background: #111; color: #eee; }}
    .card {{ border: 1px solid #333; border-radius: 8px; padding: 16px; max-width: 900px; background: #1a1a1a; }}
    .title {{ font-size: 20px; font-weight: 600; margin-bottom: 8px; }}
    .desc {{ color: #bbb; margin-bottom: 12px; }}
    pre {{ background: #0f0f0f; padding: 12px; border-radius: 6px; overflow: auto; }}
    code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, \"Liberation Mono\", \"Courier New\", monospace; }}
  </style>
  <script>
    window.__adapter_info__ = {{ hydra_runtime_loaded: false, render_mode: 'static' }};
  </script>
</head>
<body>
  <div class=\"card\">
    <div class=\"title\">Hydra Adapter Harness (Static)</div>
    <div class=\"desc\">Doc-derived code displayed without executing or loading external CDNs:</div>
    <pre><code>{code_display}</code></pre>
  </div>
</body>
</html>
"""
    else:
        # Online harness that loads hydra-synth via CDN and executes code
        html = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset=\"utf-8\" />
  <title>Hydra Adapter</title>
  <style>html,body,canvas{{margin:0;padding:0;width:100%;height:100%;background:black;}}</style>
  <script src=\"https://unpkg.com/hydra-synth\"></script>
</head>
<body>
  <script>
    const hydra = new Hydra({{ detectAudio: false }});
    // Run doc-derived code verbatim
    try {{
      {code}
    }} catch (e) {{
      console.error('Hydra code error:', e);
    }}
  </script>
  <canvas></canvas>
  </body>
</html>
"""
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8", errors="ignore") as f:
            f.write(html)
        return output_path
    else:
        fd, tmp_path = tempfile.mkstemp(suffix=".html", prefix="adapter_hydra_")
        with os.fdopen(fd, "w", encoding="utf-8", errors="ignore") as f:
            f.write(html)
        return tmp_path


def try_playwright_screenshot(html_path: str, timeout_sec: int, out_path: str) -> dict:
    start = time.time()
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        return {
            "playwright_found": False,
            "success": False,
            "stderr": f"playwright not available: {e}",
            "stdout": "",
            "duration_ms": int((time.time() - start) * 1000),
        }

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        try:
            page.goto(f"file://{html_path}", wait_until="load")
            # Allow some time for hydra to initialize and render frames
            page.wait_for_timeout(min(timeout_sec * 1000, 5000))
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            page.screenshot(path=out_path)
            return {
                "playwright_found": True,
                "success": True,
                "screenshot": out_path,
                "stderr": "",
                "stdout": "",
                "duration_ms": int((time.time() - start) * 1000),
            }
        finally:
            browser.close()


def main():
    parser = argparse.ArgumentParser(description="Hydra adapter: headless render of doc-derived code")
    parser.add_argument("--code-file", required=True, help="Path to hydra docs HTML/TXT file containing real code examples")
    parser.add_argument("--timeout", type=int, default=5, help="Time to wait for render before screenshot")
    parser.add_argument(
        "--output-json",
        default="data/processed/indexes/adapter_hydra_report.json",
        help="Path to write the JSON report",
    )
    parser.add_argument(
        "--screenshot",
        default="data/processed/indexes/hydra_adapter_output.png",
        help="Path to write the screenshot when rendering succeeds",
    )
    parser.add_argument(
        "--static",
        action="store_true",
        help="Render a static, no-CDN harness that displays code without execution",
    )
    parser.add_argument(
        "--harness",
        default=None,
        help="Path to save the harness HTML; defaults to a temp file when omitted",
    )

    args = parser.parse_args()

    report = {
        "input_source": args.code_file,
        "mode": "render",
    }

    # Read doc file and extract a real code snippet
    try:
        doc_text = read_text(args.code_file)
        report["input_chars"] = len(doc_text)
        snippet, snippet_source = extract_hydra_code_with_source(doc_text)
        report["snippet_chars"] = len(snippet)
        report["snippet_present"] = bool(snippet)
        if snippet_source:
            report["snippet_source"] = snippet_source
    except Exception as e:
        report.update({
            "success": False,
            "stderr": f"Failed to read input file: {e}",
        })
        os.makedirs(os.path.dirname(args.output_json), exist_ok=True)
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(json.dumps(report, indent=2))
        sys.exit(1)

    if not snippet:
        report.update({
            "success": False,
            "stderr": "No hydra code snippet found in input file",
        })
        os.makedirs(os.path.dirname(args.output_json), exist_ok=True)
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(json.dumps(report, indent=2))
        sys.exit(2)

    # Write harness and attempt headless render via Playwright (if available)
    harness_path = write_harness_html(snippet, static=args.static, output_path=args.harness)
    try:
        render_result = try_playwright_screenshot(harness_path, args.timeout, args.screenshot)
        report.update(render_result)
    finally:
        try:
            if args.harness is None:
                os.remove(harness_path)
        except Exception:
            pass

    os.makedirs(os.path.dirname(args.output_json), exist_ok=True)
    with open(args.output_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()