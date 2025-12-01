#!/usr/bin/env python3
"""
Comprehensive Hydra documentation crawler.
Collects API docs, function references, examples, and learning resources.
"""

import argparse
import json
import os
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse
import hashlib

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm


class HydraCrawler:
    def __init__(self, output_dir: str, delay: float = 0.5):
        self.output_dir = Path(output_dir)
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        
        # Hydra documentation URLs (corrected structure)
        self.base_urls = {
            'docs_main': 'https://hydra.ojack.xyz/docs/',
            'docs_v2': 'https://hydra.ojack.xyz/hydra-docs-v2/docs/',
            'api_reference': 'https://hydra.ojack.xyz/api/',
            'editor': 'https://hydra.ojack.xyz/',
        }
        
        # Key documentation paths to crawl
        self.doc_paths = [
            'docs/learning/getting-started/',
            'docs/learning/video-synth-basics/',
            'docs/learning/video-synth-basics/external-sources/',
            'docs/learning/extending-hydra/glsl/',
            'docs/learning/extending-hydra/extending-hydra/',
            'hydra-docs-v2/docs/learning/getting-started/',
            'hydra-docs-v2/docs/learning/extending-hydra/extending-hydra/',
        ]
    
    def setup_output_dirs(self):
        """Create output directory structure."""
        for subdir in ['api', 'docs', 'learning', 'gallery', 'functions']:
            (self.output_dir / subdir).mkdir(parents=True, exist_ok=True)
    
    def fetch_page(self, url: str) -> tuple[str, str]:
        """Fetch a page and return raw HTML and cleaned text."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get cleaned text
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return response.text, text
            
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return "", ""
    
    def save_content(self, content_type: str, identifier: str, url: str, 
                    raw_html: str, cleaned_text: str, metadata: dict = None):
        """Save content with provenance metadata."""
        timestamp = int(time.time())
        content_hash = hashlib.sha256(raw_html.encode()).hexdigest()[:16]
        
        base_filename = f"{identifier}_{timestamp}"
        subdir = self.output_dir / content_type
        
        # Save metadata
        meta = {
            'url': url,
            'timestamp': timestamp,
            'hash': content_hash,
            'content_type': content_type,
            'identifier': identifier,
            **(metadata or {})
        }
        
        with open(subdir / f"{base_filename}.json", 'w') as f:
            json.dump(meta, f, indent=2)
        
        # Save raw HTML
        with open(subdir / f"{base_filename}.html", 'w') as f:
            f.write(raw_html)
        
        # Save cleaned text
        with open(subdir / f"{base_filename}.txt", 'w') as f:
            f.write(cleaned_text)
    
    def crawl_api_reference(self):
        """Crawl Hydra API reference."""
        print("Crawling Hydra API reference...")
        
        api_url = self.base_urls['api_reference']
        raw_html, cleaned_text = self.fetch_page(api_url)
        
        if raw_html:
            self.save_content('api', 'reference', api_url, raw_html, cleaned_text, {
                'page_type': 'api_reference',
                'suite': 'hydra'
            })
    
    def crawl_docs_pages(self):
        """Crawl specific documentation pages."""
        print("Crawling Hydra documentation pages...")
        
        for doc_path in tqdm(self.doc_paths, desc="Doc Pages"):
            url = f"https://hydra.ojack.xyz/{doc_path}"
            raw_html, cleaned_text = self.fetch_page(url)
            
            if raw_html:
                # Create safe identifier from path
                safe_id = doc_path.replace('/', '_').replace('-', '_').strip('_')
                self.save_content('docs', safe_id, url, raw_html, cleaned_text, {
                    'page_type': 'documentation',
                    'path': doc_path,
                    'suite': 'hydra'
                })
            
            time.sleep(self.delay)
    
    def crawl_main_editor(self):
        """Crawl main Hydra editor page for embedded docs."""
        print("Crawling Hydra main editor...")
        
        editor_url = self.base_urls['editor']
        raw_html, cleaned_text = self.fetch_page(editor_url)
        
        if raw_html:
            self.save_content('docs', 'main_editor', editor_url, raw_html, cleaned_text, {
                'page_type': 'main_editor',
                'suite': 'hydra'
            })
    
    def run_full_crawl(self):
        """Run complete Hydra documentation crawl."""
        self.setup_output_dirs()
        
        self.crawl_api_reference()
        self.crawl_docs_pages()
        self.crawl_main_editor()
        
        print(f"Hydra crawl completed. Output saved to {self.output_dir}")


def main():
    parser = argparse.ArgumentParser(description='Crawl Hydra documentation')
    parser.add_argument('--out', required=True, help='Output directory')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between requests')
    
    args = parser.parse_args()
    
    crawler = HydraCrawler(args.out, args.delay)
    crawler.run_full_crawl()


if __name__ == '__main__':
    main()