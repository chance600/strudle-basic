#!/usr/bin/env python3
"""
Safely fetch approved audio samples into bank folders.

Design:
- Requires explicit approval via --execute; otherwise runs in dry-run.
- Reads a JSON config with a list of entries: {url, bank, filename, license, source}.
- Writes sources log at docs/compositions/samples/sources.json (append-only merge).
- Only downloads audio file extensions; skips others deterministically.

Usage:
  python scripts/fetch_samples.py \
    --config docs/compositions/sample_sources.json \
    --dest-root docs/compositions/samples \
    --execute

Notes:
- This script does not evaluate licenses; it records provided metadata.
- Keep banks aligned with Tidal usage (e.g., strings, choir, 808, nature, perc).
"""

import argparse
import json
import os
from pathlib import Path
from typing import List, Dict

import requests


AUDIO_EXTS = {".wav", ".aiff", ".aif", ".flac", ".mp3", ".m4a", ".ogg", ".aac"}


def load_config(path: Path) -> List[Dict]:
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Expect either {items: [...]} or a list
    if isinstance(data, dict) and "items" in data:
        return list(data.get("items", []))
    if isinstance(data, list):
        return data
    return []


def load_sources_log(path: Path) -> Dict:
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"items": []}
    return {"items": []}


def save_sources_log(path: Path, log: Dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2)


def valid_audio_filename(name: str) -> bool:
    ext = Path(name).suffix.lower()
    return ext in AUDIO_EXTS


def fetch(url: str, dest: Path) -> None:
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "wb") as f:
        f.write(resp.content)


def main():
    parser = argparse.ArgumentParser(description="Fetch approved audio samples into bank folders")
    parser.add_argument("--config", default="docs/compositions/sample_sources.json", help="JSON config with sample sources")
    parser.add_argument("--dest-root", default="docs/compositions/samples", help="Destination root for bank folders")
    parser.add_argument("--execute", action="store_true", help="Perform downloads (otherwise dry-run)")
    args = parser.parse_args()

    config_path = Path(args.config).resolve()
    dest_root = Path(args.dest_root).resolve()
    sources_log_path = dest_root / "sources.json"

    entries = load_config(config_path)
    if not entries:
        print(f"No entries found in {config_path}. Provide approved sources first.")
        return

    log = load_sources_log(sources_log_path)
    items = log.get("items", [])

    for e in entries:
        url = str(e.get("url", "")).strip()
        bank = str(e.get("bank", "")).strip()
        filename = str(e.get("filename", "")).strip()
        license_info = e.get("license", {})
        source_name = str(e.get("source", "")).strip()

        if not url or not bank or not filename:
            print(f"Skipping invalid entry (missing url/bank/filename): {e}")
            continue

        if not valid_audio_filename(filename):
            print(f"Skipping non-audio filename: {filename}")
            continue

        dest_path = dest_root / bank / filename
        print(f"Prepared: url={url} -> {dest_path}")
        if args.execute:
            try:
                fetch(url, dest_path)
                print(f"Downloaded: {dest_path}")
                items.append({
                    "url": url,
                    "bank": bank,
                    "filename": filename,
                    "license": license_info,
                    "source": source_name,
                })
            except Exception as ex:
                print(f"Error downloading {url}: {ex}")
        else:
            print("Dry-run. Use --execute to download.")

    log["items"] = items
    save_sources_log(sources_log_path, log)
    print(f"Sources log updated: {sources_log_path}")


if __name__ == "__main__":
    main()