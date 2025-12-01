#!/usr/bin/env python3
"""
Deterministic composer for Hydra and Strudel sets using authentic code blocks
extracted from the generated cheatsheets. No synthetic snippets are created.

Inputs:
- Cheatsheet markdown for the specified domain (e.g., docs/cheatsheets/hydra.md)

Outputs:
- docs/compositions/<domain>_set_<timestamp>.md — concatenated authentic code blocks
- data/processed/indexes/compositions_report.json — append-only report for traceability

Usage examples:
  python scripts/compose_sets.py --domain hydra --max-blocks 8 \
    --cheatsheet docs/cheatsheets/hydra.md --output-dir docs/compositions \
    --report data/processed/indexes/compositions_report.json

  python scripts/compose_sets.py --domain strudel --max-blocks 8 \
    --cheatsheet docs/cheatsheets/strudel.md --output-dir docs/compositions \
    --report data/processed/indexes/compositions_report.json
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from typing import List, Tuple, Dict, Any


DOMAIN_LANG_TAGS = {
    "hydra": ["js", "javascript", "hydra"],
    "strudel": ["js", "javascript", "strudel", "tidal"],
}


FENCE_PATTERN = re.compile(
    r"```([a-zA-Z0-9_-]*)\n(.*?)```",
    re.DOTALL | re.MULTILINE,
)


def read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def extract_code_blocks(markdown: str, domain: str) -> List[Tuple[str, str]]:
    """Return list of (lang, code) fences for the domain.

    Inclusion rules:
    - If a language tag is present, it must match DOMAIN_LANG_TAGS[domain].
    - If no language tag is present, include the block (cheatsheets are domain-specific).
    """
    tags = set(DOMAIN_LANG_TAGS.get(domain, []))
    blocks: List[Tuple[str, str]] = []
    for match in FENCE_PATTERN.finditer(markdown):
        lang = (match.group(1) or "").strip().lower()
        code = match.group(2).strip()
        if not code:
            continue
        if not lang:
            # Cheatsheets are domain-specific; accept untagged fences.
            blocks.append((domain, code))
            continue
        if lang.lower() in tags:
            blocks.append((lang, code))
    return blocks


def pick_blocks(blocks: List[Tuple[str, str]], max_blocks: int) -> List[Tuple[str, str]]:
    """Deterministically pick up to max_blocks using a stable order and length heuristic.

    We sort by (len(code), lang) ascending and take the first N. This is deterministic
    given a fixed cheatsheet input and avoids any randomization.
    """
    sorted_blocks = sorted(blocks, key=lambda b: (len(b[1]), b[0]))
    return sorted_blocks[:max_blocks]


def apply_filters(
    blocks: List[Tuple[str, str]],
    includes: List[str],
    excludes: List[str],
    max_blocks: int,
) -> List[Tuple[str, str]]:
    """Apply include/exclude filters deterministically.

    - Includes: prioritize blocks containing any include substring (case-insensitive)
    - Excludes: drop blocks containing any exclude substring (case-insensitive)
    - Within each group, use pick_blocks ordering for determinism
    - If includes are provided, fill with non-matching blocks to reach max_blocks
    """
    if not blocks:
        return []
    inc_norm = [s.lower() for s in includes or [] if s]
    exc_norm = [s.lower() for s in excludes or [] if s]

    def keep(b: Tuple[str, str]) -> bool:
        text = b[1].lower()
        if exc_norm and any(x in text for x in exc_norm):
            return False
        return True

    filtered = [b for b in blocks if keep(b)]
    if not inc_norm:
        return pick_blocks(filtered, max_blocks)

    def matches_inc(b: Tuple[str, str]) -> bool:
        text = b[1].lower()
        return any(x in text for x in inc_norm)

    inc_blocks = [b for b in filtered if matches_inc(b)]
    non_inc_blocks = [b for b in filtered if not matches_inc(b)]

    picked_inc = pick_blocks(inc_blocks, max_blocks)
    if len(picked_inc) >= max_blocks:
        return picked_inc[:max_blocks]
    # Fill from non-include blocks
    fill_needed = max_blocks - len(picked_inc)
    picked_fill = pick_blocks(non_inc_blocks, fill_needed)
    return picked_inc + picked_fill


def extract_tokens(domain: str, code: str) -> List[str]:
    """Extract rough tokens from code for diversity scoring.

    Deterministic, domain-aware but conservative. Avoids heavy parsing.
    """
    text = code.lower()
    tokens: List[str] = []
    if domain == "strudel":
        # Common pattern/instrument and transform tokens
        pats = [
            r"\bstack\b", r"\bseq\b", r"\barp\b", r"\bspread\b", r"\beuclid\b",
            r"\bfast\b", r"\bslow\b", r"\brev\b", r"\blegato\b", r"\bgain\b",
            r"\bnote\b", r"\bscale\b", r"\bchord\b",
            # Drums and common instruments
            r"\bbd\b", r"\bsd\b", r"\bhh\b", r"\boh\b", r"\bcy\b", r"\brim\b", r"\bcp\b",
            r"\bsaw\b", r"\bmt\b", r"\bcb\b", r"\bac\b", r"\blt\b", r"\bht\b",
        ]
        for p in pats:
            for m in re.finditer(p, text):
                tokens.append(m.group(0))
    elif domain == "hydra":
        # Common sources and ops
        pats = [
            r"\bosc\b", r"\bnoise\b", r"\bshape\b", r"\bgradient\b", r"\bvoronoi\b",
            r"\brotate\b", r"\bmodulate\b", r"\bkaleidoscope\b", r"\bblend\b", r"\bcolor\b",
            r"\bout\b", r"\bchannel\b", r"\bbrightness\b",
        ]
        for p in pats:
            for m in re.finditer(p, text):
                tokens.append(m.group(0))
    else:
        # Fallback: split by non-word boundaries
        tokens = re.findall(r"[a-zA-Z_]+", text)
    # Deduplicate while preserving discovery order
    seen: Dict[str, bool] = {}
    uniq = []
    for t in tokens:
        if t not in seen:
            seen[t] = True
            uniq.append(t)
    return uniq


def pick_diversity(blocks: List[Tuple[str, str]], domain: str, max_blocks: int) -> List[Tuple[str, str]]:
    """Greedy selection to maximize unique token coverage.

    Deterministic tie-breaking: prefer shorter code and lexicographic order of lang+code.
    """
    if not blocks:
        return []
    # Precompute token sets
    enriched = [
        (lang, code, set(extract_tokens(domain, code))) for (lang, code) in blocks
    ]
    # Sort candidates deterministically by length then lang+prefix
    enriched.sort(key=lambda x: (len(x[1]), x[0], x[1][:40]))
    picked: List[Tuple[str, str]] = []
    seen_tokens: set = set()
    for (lang, code, toks) in enriched:
        # Marginal gain: number of new tokens introduced
        gain = len(toks - seen_tokens)
        if gain == 0 and len(picked) < max_blocks:
            # Allow some filler only if we still need slots and have low coverage
            # but prefer entries with at least minimal content
            pass
        # Greedy rule: pick if it adds any new tokens or we still need slots
        if gain > 0 or len(picked) < max_blocks:
            picked.append((lang, code))
            seen_tokens |= toks
            if len(picked) >= max_blocks:
                break
    # If not enough, fill remaining deterministically
    if len(picked) < max_blocks:
        for (lang, code, toks) in enriched:
            pair = (lang, code)
            if pair in picked:
                continue
            picked.append(pair)
            if len(picked) >= max_blocks:
                break
    return picked[:max_blocks]


def write_set(domain: str, picked: List[Tuple[str, str]], output_dir: str) -> str:
    os.makedirs(output_dir, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(output_dir, f"{domain}_set_{ts}.md")
    lines = [f"# {domain.title()} Set (Authentic Snippets)\n", "\n"]
    lines.append(
        "Note: This set concatenates authentic code blocks extracted from the domain cheatsheet.\n"
    )
    lines.append("\n")
    for i, (lang, code) in enumerate(picked, start=1):
        lines.append(f"## Snippet {i} ({lang})\n")
        lines.append("\n")
        lines.append(f"```{lang}\n{code}\n```\n")
        lines.append("\n")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("".join(lines))
    # Also write/update a stable latest file for easy preview links.
    latest_path = os.path.join(output_dir, f"{domain}_latest.md")
    try:
        with open(latest_path, "w", encoding="utf-8") as f:
            f.write("".join(lines))
    except Exception:
        pass
    return out_path


def append_report(report_path: str, entry: dict) -> None:
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    data = []
    if os.path.exists(report_path):
        try:
            with open(report_path, "r", encoding="utf-8") as f:
                data = json.load(f) or []
                if not isinstance(data, list):
                    data = []
        except Exception:
            # If the report is malformed, start fresh but keep everything local.
            data = []
    data.append(entry)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def try_extract_from_chunks(domain: str, max_blocks: int) -> List[Tuple[str, str]]:
    """Fallback: scan data/processed/chunks/*.json for authentic code blocks.

    We only include fenced code blocks or lines that match conservative domain heuristics.
    No synthetic content is created — everything is derived from chunk contents.
    Returns raw candidate blocks; final picking/filtering is applied by the caller.
    """
    base = os.path.join("data", "processed", "chunks")
    if not os.path.isdir(base):
        return []
    candidates: List[Tuple[str, str]] = []
    # Heuristics by domain for inline code when fences aren't present
    if domain == "hydra":
        inline_pat = re.compile(r"(?:osc|noise|shape|gradient)\s*\(.*?\)(?:\.[a-zA-Z_]+\(.*?\))*", re.DOTALL)
    elif domain == "strudel":
        # Strudel snippets should include quoted patterns to be directly playable.
        inline_pat = re.compile(r"(?:stack|seq|arp|chop|spread|euclid|swing|fast|slow)\s*\(.*?\)", re.DOTALL)
    else:
        inline_pat = None

    # Iterate files deterministically
    for name in sorted(os.listdir(base)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(base, name)
        try:
            with open(path, "r", encoding="utf-8") as f:
                obj: Dict[str, Any] = json.load(f)
        except Exception:
            continue
        content = obj.get("content") or obj.get("text") or ""
        if not content:
            continue
        # Domain gating by metadata where available
        m_domain = (obj.get("domain") or obj.get("source_type") or "").lower()
        if domain not in m_domain and domain not in (obj.get("domain") or "").lower():
            # As a safeguard, allow hydra chunks that mention hydra-specific tokens
            if domain == "hydra" and not re.search(r"\bhydra\b", content, re.IGNORECASE):
                continue
            if domain == "strudel" and not re.search(r"\bstrudel|tidal\b", content, re.IGNORECASE):
                continue

        # Prefer fenced blocks
        for match in FENCE_PATTERN.finditer(content):
            lang = (match.group(1) or "").strip().lower() or domain
            code = match.group(2).strip()
            if not code:
                continue
            candidates.append((lang, code))
            if len(candidates) >= max_blocks * 2:
                break
        if len(candidates) >= max_blocks * 2:
            break

        # If no fences, try conservative inline patterns
        if inline_pat:
            for m in inline_pat.finditer(content):
                snippet = m.group(0).strip()
                # Avoid very short or obviously non-code matches
                if len(snippet) < 12:
                    continue
                # Strudel: require at least one quoted token to be immediately playable
                if domain == "strudel" and '"' not in snippet and "'" not in snippet:
                    continue
                candidates.append((domain, snippet))
                if len(candidates) >= max_blocks * 2:
                    break
        if len(candidates) >= max_blocks * 2:
            break

    return candidates


def main() -> int:
    parser = argparse.ArgumentParser(description="Compose authentic sets from cheatsheets")
    parser.add_argument("--domain", choices=["hydra", "strudel"], required=True)
    parser.add_argument("--cheatsheet", required=True)
    parser.add_argument("--output-dir", default="docs/compositions")
    parser.add_argument("--max-blocks", type=int, default=8)
    parser.add_argument("--report", default="data/processed/indexes/compositions_report.json")
    parser.add_argument(
        "--strategy",
        choices=["length", "diversity"],
        default="length",
        help="Block selection strategy: length (default) or diversity",
    )
    parser.add_argument(
        "--include",
        action="append",
        help="Substring to prioritize in blocks (repeat or comma-separate)",
        default=[],
    )
    parser.add_argument(
        "--exclude",
        action="append",
        help="Substring to exclude from blocks (repeat or comma-separate)",
        default=[],
    )
    args = parser.parse_args()

    # Read cheatsheet and extract blocks
    if not os.path.exists(args.cheatsheet):
        print(f"Cheatsheet not found: {args.cheatsheet}", file=sys.stderr)
        return 2
    content = read_file(args.cheatsheet)
    # Normalize include/exclude lists (support comma-separated entries)
    def normalize(parts: List[str]) -> List[str]:
        out: List[str] = []
        for p in parts:
            if not p:
                continue
            out.extend([x.strip() for x in p.split(",") if x.strip()])
        return out

    includes = normalize(args.include)
    excludes = normalize(args.exclude)

    blocks = extract_code_blocks(content, args.domain)
    if blocks:
        filtered = apply_filters(blocks, includes, excludes, args.max_blocks * 3)
        picked = (
            pick_blocks(filtered, args.max_blocks)
            if args.strategy == "length"
            else pick_diversity(filtered, args.domain, args.max_blocks)
        )
    else:
        print(f"No code fences found for domain={args.domain} in {args.cheatsheet}; scanning chunks...")
        candidates = try_extract_from_chunks(args.domain, args.max_blocks)
        filtered = apply_filters(candidates, includes, excludes, args.max_blocks * 3)
        picked = (
            pick_blocks(filtered, args.max_blocks)
            if args.strategy == "length"
            else pick_diversity(filtered, args.domain, args.max_blocks)
        )

    out_path = write_set(args.domain, picked, args.output_dir)

    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "domain": args.domain,
        "cheatsheet": args.cheatsheet,
        "output_path": out_path,
        "max_blocks": args.max_blocks,
        "picked_count": len(picked),
        "total_blocks": len(blocks),
        "includes": includes,
        "excludes": excludes,
        "strategy": args.strategy,
    }
    append_report(args.report, entry)
    print(f"Composed set for {args.domain}: {out_path} (picked {len(picked)} of {len(blocks)} blocks)")
    print(f"Report updated: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())