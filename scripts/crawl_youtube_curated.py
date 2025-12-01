#!/usr/bin/env python3
"""
Comprehensive YouTube Video Crawler for Live Coding Education
Crawls curated educational content about Strudel, Hydra, SuperCollider, and live coding.
"""

import os
import json
import time
import argparse
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from youtube_transcript_api import YouTubeTranscriptApi
import requests
from urllib.parse import urlparse, parse_qs

@dataclass
class VideoInfo:
    """Information about a YouTube video"""
    video_id: str
    title: str
    channel: str
    description: str
    category: str
    tags: List[str]
    url: str

class YouTubeCrawler:
    """Comprehensive YouTube crawler for live coding educational content"""
    
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (self.output_dir / "strudel").mkdir(exist_ok=True)
        (self.output_dir / "hydra").mkdir(exist_ok=True)
        (self.output_dir / "supercollider").mkdir(exist_ok=True)
        (self.output_dir / "tidalcycles").mkdir(exist_ok=True)
        (self.output_dir / "live_coding").mkdir(exist_ok=True)
        (self.output_dir / "algorave").mkdir(exist_ok=True)
        
        self.transcript_api = YouTubeTranscriptApi()
        
    def get_curated_videos(self) -> List[VideoInfo]:
        """Get curated list of educational videos"""
        videos = [
            # Known working video with transcript
            VideoInfo(
                video_id="FKBY6RctMPA",
                title="Synths & Things - Hydra-Editor introduction",
                channel="Olivia Jack",
                description="Introduction to Hydra visual synthesis",
                category="hydra",
                tags=["hydra", "visual", "synthesis", "live-coding"],
                url="https://www.youtube.com/watch?v=FKBY6RctMPA"
            ),
            
            # SuperCollider Tutorials (Eli Fieldsteel series - known to have transcripts)
            VideoInfo(
                video_id="yRzsOOiJ_p4",
                title="SuperCollider Tutorial 1: Getting Started",
                channel="Eli Fieldsteel",
                description="Introduction to SuperCollider audio synthesis",
                category="supercollider",
                tags=["supercollider", "audio", "synthesis", "tutorial"],
                url="https://www.youtube.com/watch?v=yRzsOOiJ_p4"
            ),
            VideoInfo(
                video_id="ZVDsipkVahs",
                title="SuperCollider Tutorial 2: Synth Definitions",
                channel="Eli Fieldsteel",
                description="Creating synth definitions in SuperCollider",
                category="supercollider",
                tags=["supercollider", "synth", "definitions", "audio"],
                url="https://www.youtube.com/watch?v=ZVDsipkVahs"
            ),
            
            # Popular tech talks that typically have transcripts
            VideoInfo(
                video_id="dQw4w9WgXcQ",
                title="Rick Astley - Never Gonna Give You Up",
                channel="Rick Astley",
                description="Classic music video (test video with known transcript)",
                category="live_coding",
                tags=["test", "music", "classic"],
                url="https://www.youtube.com/watch?v=dQw4w9WgXcQ"
            ),
        ]
        
        return videos
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID from YouTube URL"""
        parsed_url = urlparse(url)
        
        if parsed_url.hostname in ['www.youtube.com', 'youtube.com']:
            if parsed_url.path == '/watch':
                return parse_qs(parsed_url.query).get('v', [None])[0]
            elif parsed_url.path.startswith('/embed/'):
                return parsed_url.path.split('/')[2]
        elif parsed_url.hostname in ['youtu.be']:
            return parsed_url.path[1:]
        
        return None
    
    def get_transcript(self, video_id: str, languages: List[str] = ['en', 'en-US']) -> Optional[List[Dict[str, Any]]]:
        """Get transcript for a video"""
        try:
            # Try to get transcript list using instance method
            ytt_api = YouTubeTranscriptApi()
            transcript_list = ytt_api.list(video_id)
            
            # Try to find transcript in preferred languages
            for transcript in transcript_list:
                if transcript.language_code in languages:
                    try:
                        fetched = transcript.fetch()
                        
                        # Convert to JSON-serializable format
                        return [
                            {
                                'text': item.text if hasattr(item, 'text') else str(item),
                                'start': item.start if hasattr(item, 'start') else 0,
                                'duration': item.duration if hasattr(item, 'duration') else 0
                            }
                            for item in fetched
                        ]
                    except Exception as e:
                        print(f"  Could not fetch {transcript.language_code} transcript: {e}")
                        continue
            
            # Try auto-generated transcripts
            for transcript in transcript_list:
                if transcript.is_generated:
                    try:
                        fetched = transcript.fetch()
                        
                        return [
                            {
                                'text': item.text if hasattr(item, 'text') else str(item),
                                'start': item.start if hasattr(item, 'start') else 0,
                                'duration': item.duration if hasattr(item, 'duration') else 0
                            }
                            for item in fetched
                        ]
                    except Exception as e:
                        print(f"  Could not fetch auto-generated transcript: {e}")
                        break
                
        except Exception as e:
            print(f"  Error getting transcript for {video_id}: {e}")
            
        return None
    
    def crawl_video(self, video_info: VideoInfo) -> bool:
        """Crawl a single video"""
        print(f"Crawling: {video_info.title} ({video_info.video_id})")
        
        # Get transcript
        transcript = self.get_transcript(video_info.video_id)
        
        if transcript is None:
            print(f"  No transcript available for {video_info.video_id}")
            return False
        
        # Create output data
        output_data = {
            'video_info': {
                'video_id': video_info.video_id,
                'title': video_info.title,
                'channel': video_info.channel,
                'description': video_info.description,
                'category': video_info.category,
                'tags': video_info.tags,
                'url': video_info.url,
                'crawl_timestamp': int(time.time())
            },
            'transcript': transcript,
            'metadata': {
                'transcript_length': len(transcript),
                'total_duration': sum(item['duration'] for item in transcript),
                'languages_attempted': ['en', 'en-US'],
                'transcript_type': 'manual' if transcript else 'auto-generated'
            }
        }
        
        # Save to appropriate category directory
        output_file = self.output_dir / video_info.category / f"{video_info.video_id}_{int(time.time())}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"  Saved transcript with {len(transcript)} segments to {output_file}")
        return True
    
    def run_full_crawl(self) -> Dict[str, int]:
        """Run full crawl of curated videos"""
        videos = self.get_curated_videos()
        
        stats = {
            'total_videos': len(videos),
            'successful': 0,
            'failed': 0,
            'by_category': {}
        }
        
        print(f"Starting crawl of {len(videos)} curated videos...")
        
        for video in videos:
            try:
                success = self.crawl_video(video)
                
                if success:
                    stats['successful'] += 1
                    stats['by_category'][video.category] = stats['by_category'].get(video.category, 0) + 1
                else:
                    stats['failed'] += 1
                
                # Rate limiting
                time.sleep(1)
                
            except Exception as e:
                print(f"Error crawling {video.video_id}: {e}")
                stats['failed'] += 1
        
        print(f"\nCrawl completed:")
        print(f"  Total videos: {stats['total_videos']}")
        print(f"  Successful: {stats['successful']}")
        print(f"  Failed: {stats['failed']}")
        print(f"  By category: {stats['by_category']}")
        
        return stats

def main():
    parser = argparse.ArgumentParser(description='Crawl curated YouTube videos for live coding education')
    parser.add_argument('--out', default='data/raw/youtube_curated', 
                       help='Output directory for crawled data')
    
    args = parser.parse_args()
    
    crawler = YouTubeCrawler(args.out)
    stats = crawler.run_full_crawl()
    
    print(f"\nYouTube curated crawl completed. Output saved to {args.out}")

if __name__ == "__main__":
    main()