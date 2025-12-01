#!/usr/bin/env python3
"""
Fetch YouTube transcripts for referenced videos and store them with provenance.

Usage:
  python scripts/transcribe_youtube.py --url <VIDEO_URL> --out data/raw/youtube

Dependencies:
  pip install youtube-transcript-api tqdm
"""

import argparse
import os
import time
from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import YouTubeTranscriptApi
from tqdm import tqdm


def extract_video_id(url: str) -> str:
    # Handles standard YouTube URLs; expand if needed
    parsed = urlparse(url)
    if parsed.hostname in {"www.youtube.com", "youtube.com"}:
        qs = parse_qs(parsed.query)
        return qs.get("v", [""])[0]
    if parsed.hostname in {"youtu.be"}:
        return parsed.path.lstrip("/")
    return url  # fallback


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--out", default="data/raw/youtube")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    vid = extract_video_id(args.url)

    try:
        ytt_api = YouTubeTranscriptApi()
        # Check available languages first
        available = ytt_api.list(vid)
        preferred_lang = "en"
        # Attempt to fetch English first; fallback to default
        try:
            fetched = ytt_api.fetch(vid, languages=[preferred_lang])
            language = preferred_lang
        except Exception:
            fetched = ytt_api.fetch(vid)
            language = getattr(available, "language", None) if hasattr(available, "language") else None
        # `fetched` is an iterable of transcript snippets; convert to plain dicts
        transcript = [
            {
                "text": getattr(s, "text", None),
                "start": getattr(s, "start", None),
                "duration": getattr(s, "duration", None),
            }
            for s in fetched
        ]
    except Exception as e:
        print(f"Error fetching transcript: {e}")
        return

    ts = int(time.time())
    out_path = os.path.join(args.out, f"{vid}_{ts}.json")
    import json
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"video_id": vid, "url": args.url, "timestamp": ts, "language": language, "segments": transcript}, f, indent=2)

    print(f"Saved transcript to {out_path}")


if __name__ == "__main__":
    main()