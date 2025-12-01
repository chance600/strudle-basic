#!/usr/bin/env python3
"""
Generate a deterministic samples manifest from a root directory.

Purpose:
- Scan a samples root (e.g., docs/compositions/samples) and produce a JSON manifest
  that future automation can use to insert authentic samples into a Tidal piece.

Guarantees:
- No synthetic entries: only files present on disk are indexed.
- Deterministic ordering: paths sorted lexicographically.
- Privacy-preserving: reads local files only, no network.

Manifest schema (top-level keys):
- meta: { root, generated_at_iso, total_files }
- banks: [ { bank, count, files: [relative_paths], tags: [strings], suggested_tidal: { s, n_range } } ]

Usage:
  python scripts/generate_samples_manifest.py \
    --samples-dir docs/compositions/samples \
    --output docs/compositions/samples_manifest.json

Then in SuperCollider:
  ~dirt.loadSamples("/absolute/path/to/docs/compositions/samples");

And in Tidal (example once samples exist under a bank):
  d10 $ s "strings" # n "0 1 2"  -- indices derive from file ordering
"""

import argparse
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List


AUDIO_EXTS = {".wav", ".aiff", ".aif", ".flac", ".mp3", ".m4a", ".ogg", ".aac"}


def scan_banks(root: Path) -> Dict[str, List[Path]]:
    """Return mapping of bank name -> list of audio file Paths (sorted)."""
    banks: Dict[str, List[Path]] = {}
    if not root.exists():
        return banks

    # Each immediate subdirectory of root is a bank
    for bank_dir in sorted([p for p in root.iterdir() if p.is_dir()]):
        files: List[Path] = []
        for dirpath, _, filenames in os.walk(bank_dir):
            for name in filenames:
                ext = Path(name).suffix.lower()
                if ext in AUDIO_EXTS:
                    files.append(Path(dirpath) / name)
        files = sorted(files)
        banks[bank_dir.name] = files
    return banks


def derive_tags(bank: str) -> List[str]:
    """Deterministically derive tags from bank name using simple heuristics."""
    b = bank.lower()
    tags: List[str] = []
    if any(k in b for k in ["string", "violin", "cello", "orch", "brass"]):
        tags.append("orchestral")
    if "choir" in b or "vox" in b or "vocal" in b:
        tags.append("choir")
    if "808" in b or "trap" in b:
        tags.append("bass")
    if any(k in b for k in ["bird", "rain", "water", "forest", "nature", "wind"]):
        tags.append("nature")
    if "perc" in b or "drum" in b:
        tags.append("percussion")
    return tags


def build_manifest(root: Path) -> Dict:
    banks = scan_banks(root)
    total_files = sum(len(v) for v in banks.values())
    items = []
    for bank, files in banks.items():
        rel_files = [str(Path(".") / f.relative_to(root)) for f in files]
        count = len(files)
        n_range = [0, max(0, count - 1)]
        items.append({
            "bank": bank,
            "count": count,
            "files": rel_files,
            "tags": derive_tags(bank),
            "suggested_tidal": {
                "s": bank,
                "n_range": n_range,
            },
        })

    manifest = {
        "meta": {
            "root": str(root),
            "generated_at_iso": datetime.now(timezone.utc).isoformat(),
            "total_files": total_files,
        },
        "banks": items,
    }
    return manifest


def main():
    parser = argparse.ArgumentParser(description="Generate deterministic samples manifest")
    parser.add_argument("--samples-dir", default="docs/compositions/samples", help="Root directory of sample banks")
    parser.add_argument("--output", default="docs/compositions/samples_manifest.json", help="Output manifest JSON path")
    args = parser.parse_args()

    samples_root = Path(os.path.expanduser(args.samples_dir)).resolve()
    output_path = Path(os.path.expanduser(args.output)).resolve()

    manifest = build_manifest(samples_root)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"Manifest written: {output_path}")


if __name__ == "__main__":
    main()