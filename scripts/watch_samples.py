#!/usr/bin/env python3
"""
Watch a directory for new/updated audio samples and maintain a deterministic JSON index.

Goals:
- Zero synthetic/mock data: index only real files discovered on disk.
- Deterministic, privacy-preserving local processing.
- Safe writes with atomic file updates.

Usage:
  python scripts/watch_samples.py \
    --watch-dir data/samples/note \
    --output data/processed/samples/index.json \
    --interval 2

Notes:
- This script does not move or modify audio files; it only records metadata.
- It is agnostic to source (Ableton Note export, DJ app recordings, AI app renders).
- Metadata captured by default: path, size, mtime, extension. Optional audio probes
  (duration, bpm) can be added later once reliable, domain-consistent libs are chosen.
"""

import argparse
import json
import os
import sys
import time
import hashlib
from datetime import datetime, timezone
from typing import Dict, List


AUDIO_EXTS = {
    ".wav", ".aiff", ".aif", ".flac", ".mp3", ".m4a", ".ogg", ".aac"
}


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _atomic_write_json(path: str, data: Dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def _file_hash(path: str, block_size: int = 1 << 20) -> str:
    """Compute a stable content hash. Used to detect updates when mtime/size change.
    Avoid for very large files if performance is critical.
    """
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(block_size)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def scan_dir(root: str) -> List[str]:
    files = []
    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            ext = os.path.splitext(name)[1].lower()
            if ext in AUDIO_EXTS:
                files.append(os.path.join(dirpath, name))
    files.sort()
    return files


def build_record(path: str) -> Dict:
    st = os.stat(path)
    return {
        "path": os.path.relpath(path),
        "abs_path": os.path.abspath(path),
        "size": st.st_size,
        "mtime": int(st.st_mtime),
        "ext": os.path.splitext(path)[1].lower(),
        "hash": _file_hash(path),
    }


def main():
    parser = argparse.ArgumentParser(description="Watch directory and index audio samples")
    parser.add_argument("--watch-dir", default="data/samples/note", help="Directory to watch for audio files")
    parser.add_argument("--output", default="data/processed/samples/index.json", help="Output JSON index path")
    parser.add_argument("--interval", type=float, default=2.0, help="Polling interval (seconds)")
    parser.add_argument("--once", action="store_true", help="Run a single scan and exit")
    args = parser.parse_args()

    watch_dir = os.path.expanduser(args.watch_dir)
    output = os.path.expanduser(args.output)

    os.makedirs(os.path.dirname(output), exist_ok=True)
    os.makedirs(watch_dir, exist_ok=True)

    # Load prior index if exists
    if os.path.exists(output):
        try:
            with open(output, "r", encoding="utf-8") as f:
                index = json.load(f)
        except Exception:
            index = {"items": [], "meta": {}}
    else:
        index = {"items": [], "meta": {}}

    # Normalize existing items into dict for faster lookup
    items_by_path: Dict[str, Dict] = {item.get("abs_path", item.get("path", "")): item for item in index.get("items", [])}

    def persist(reason: str) -> None:
        index["items"] = list(items_by_path.values())
        index["meta"] = {
            "updated_at": _iso_now(),
            "count": len(items_by_path),
            "watch_dir": os.path.abspath(watch_dir),
            "reason": reason,
        }
        _atomic_write_json(output, index)
        print(f"[watch_samples] wrote index: {output} (count={len(items_by_path)}) reason={reason}")

    # Initial scan
    files = scan_dir(watch_dir)
    changed = False
    for f in files:
        rec = build_record(f)
        if rec["abs_path"] not in items_by_path:
            items_by_path[rec["abs_path"]] = rec
            changed = True
        else:
            prev = items_by_path[rec["abs_path"]]
            if prev.get("size") != rec["size"] or prev.get("mtime") != rec["mtime"] or prev.get("hash") != rec["hash"]:
                items_by_path[rec["abs_path"]] = rec
                changed = True

    # Remove deleted files
    for p in list(items_by_path.keys()):
        if not os.path.exists(p):
            del items_by_path[p]
            changed = True

    if changed:
        persist("initial_scan")
    else:
        print(f"[watch_samples] no changes on initial scan, count={len(items_by_path)}")

    if args.once:
        sys.exit(0)

    # Watch loop
    try:
        while True:
            time.sleep(args.interval)
            files = scan_dir(watch_dir)
            loop_changed = False
            seen = set()
            for f in files:
                rec = build_record(f)
                seen.add(rec["abs_path"])
                if rec["abs_path"] not in items_by_path:
                    items_by_path[rec["abs_path"]] = rec
                    loop_changed = True
                else:
                    prev = items_by_path[rec["abs_path"]]
                    if prev.get("size") != rec["size"] or prev.get("mtime") != rec["mtime"] or prev.get("hash") != rec["hash"]:
                        items_by_path[rec["abs_path"]] = rec
                        loop_changed = True
            # detect deletions
            for p in list(items_by_path.keys()):
                if p not in seen and not os.path.exists(p):
                    del items_by_path[p]
                    loop_changed = True

            if loop_changed:
                persist("change_detected")
    except KeyboardInterrupt:
        print("[watch_samples] stopped by user")


if __name__ == "__main__":
    main()