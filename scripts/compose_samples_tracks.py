#!/usr/bin/env python3
"""
Compose Tidal track stubs from a deterministic samples manifest.

Reads docs/compositions/samples_manifest.json and writes
docs/compositions/sample_tracks_user_d_minor.tidal with commented lines
ready to evaluate once samples are loaded in SuperCollider.

Deterministic behavior:
- Banks are processed in lexical order.
- For each bank, select first few indices in range.
- Tags guide suggested placement (orchestral/choir/bass/nature/percussion).

Usage:
  python scripts/compose_samples_tracks.py \
    --manifest docs/compositions/samples_manifest.json \
    --output docs/compositions/sample_tracks_user_d_minor.tidal
"""

import argparse
import json
from pathlib import Path


def load_manifest(path: Path) -> dict:
    if not path.exists():
        return {"meta": {}, "banks": []}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def pick_indices(count: int, max_pick: int = 4) -> str:
    if count <= 0:
        return ""
    picks = [str(i) for i in range(min(count, max_pick))]
    return " ".join(picks)


def compose(manifest: dict) -> str:
    lines = []
    lines.append("-- Sample tracks composed from samples_manifest.json (deterministic stubs)")
    lines.append("-- Uncomment after loading samples in SuperCollider: ~dirt.loadSamples(\"/absolute/path/to/docs/compositions/samples\");")
    lines.append("")

    banks = manifest.get("banks", [])
    if not banks:
        lines.append("-- No banks found in manifest. Add samples and regenerate the manifest.")
        return "\n".join(lines) + "\n"

    # Sort by bank name
    banks = sorted(banks, key=lambda b: b.get("bank", ""))

    for b in banks:
        bank = b.get("bank", "")
        count = int(b.get("count", 0))
        tags = b.get("tags", [])
        idxs = pick_indices(count)
        idxs = idxs if idxs else "0"

        comment = f"-- bank={bank} tags={','.join(tags)} count={count}"
        lines.append(comment)

        # Suggest track id by tag
        if "orchestral" in tags:
            tid = "d12"
        elif "choir" in tags:
            tid = "d13"
        elif "bass" in tags:
            tid = "d14"
        elif "nature" in tags:
            tid = "d15"
        elif "percussion" in tags:
            tid = "d16"
        else:
            tid = "d17"

        line = f"-- {tid} $ s \"{bank}\" # n \"{idxs}\" # slow 2"
        lines.append(line)
        lines.append("")

    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Compose Tidal sample stubs from manifest")
    parser.add_argument("--manifest", default="docs/compositions/samples_manifest.json", help="Path to samples manifest JSON")
    parser.add_argument("--output", default="docs/compositions/sample_tracks_user_d_minor.tidal", help="Output Tidal file with commented stubs")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    out_path = Path(args.output).resolve()

    data = load_manifest(manifest_path)
    tidal = compose(data)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(tidal)

    print(f"Wrote sample tracks stubs: {out_path}")


if __name__ == "__main__":
    main()