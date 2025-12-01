#!/usr/bin/env python3
"""
Comprehensive SuperCollider and SuperDirt documentation crawler.
Focuses on SuperDirt-relevant SC docs, OSC parameters, and audio synthesis.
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


class SuperColliderCrawler:
    def __init__(self, output_dir: str, delay: float = 0.5):
        self.output_dir = Path(output_dir)
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        
        # SuperCollider and SuperDirt documentation sources
        self.sources = {
            'superdirt_github': 'https://github.com/musikinformatik/SuperDirt',
            'supercollider_docs': 'https://doc.sccode.org/',
            'tidalcycles_docs': 'https://tidalcycles.org/docs/',
            'superdirt_samples': 'https://github.com/musikinformatik/SuperDirt/tree/develop/samples',
        }
        
        # Key SuperCollider documentation paths for SuperDirt
        self.sc_doc_paths = [
            'Classes/SynthDef.html',
            'Classes/Synth.html',
            'Classes/OSCdef.html',
            'Classes/NetAddr.html',
            'Classes/Server.html',
            'Classes/SynthDesc.html',
            'Guides/Intro-to-Objects.html',
            'Guides/SynthDefs-versus-Synths.html',
            'Tutorials/Getting-Started/14-Scheduling.html',
            'Reference/Server-Command-Reference.html',
        ]
        
        # GitHub API endpoints for SuperDirt
        self.github_api_base = 'https://api.github.com/repos/musikinformatik/SuperDirt'
    
    def setup_output_dirs(self):
        """Create output directory structure."""
        for subdir in ['superdirt', 'supercollider', 'tidalcycles', 'samples']:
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
    
    def fetch_github_content(self, path: str) -> tuple[str, str]:
        """Fetch content from GitHub API."""
        try:
            url = f"{self.github_api_base}/contents/{path}"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if isinstance(data, list):
                # Directory listing
                content = json.dumps(data, indent=2)
                return content, content
            else:
                # File content
                if data.get('content'):
                    import base64
                    content = base64.b64decode(data['content']).decode('utf-8')
                    return content, content
                else:
                    return "", ""
                    
        except Exception as e:
            print(f"Error fetching GitHub content {path}: {e}")
            return "", ""
    
    def save_content(self, content_type: str, identifier: str, url: str, 
                    raw_content: str, cleaned_text: str, metadata: dict = None):
        """Save content with provenance metadata."""
        timestamp = int(time.time())
        content_hash = hashlib.sha256(raw_content.encode()).hexdigest()[:16]
        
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
        
        # Save raw content (HTML or code)
        ext = '.html' if content_type in ['supercollider'] else '.txt'
        with open(subdir / f"{base_filename}{ext}", 'w') as f:
            f.write(raw_content)
        
        # Save cleaned text
        with open(subdir / f"{base_filename}_clean.txt", 'w') as f:
            f.write(cleaned_text)
    
    def crawl_superdirt_github(self):
        """Crawl SuperDirt GitHub repository for README and key files."""
        print("Crawling SuperDirt GitHub repository...")
        
        # Main README
        readme_content, readme_text = self.fetch_github_content('README.md')
        if readme_content:
            self.save_content('superdirt', 'readme', 
                            f"{self.sources['superdirt_github']}/blob/develop/README.md",
                            readme_content, readme_text, {
                                'file_type': 'readme',
                                'suite': 'superdirt'
                            })
        
        # Key SuperCollider files
        sc_files = [
            'classes/DirtOrbit.sc',
            'classes/DirtEvent.sc',
            'classes/DirtSynth.sc',
            'classes/DirtSoundLibrary.sc',
            'hacks/DirtSamples.sc',
        ]
        
        for sc_file in tqdm(sc_files, desc="SuperDirt SC Files"):
            content, text = self.fetch_github_content(sc_file)
            if content:
                safe_name = sc_file.replace('/', '_').replace('.sc', '')
                self.save_content('superdirt', safe_name,
                                f"{self.sources['superdirt_github']}/blob/develop/{sc_file}",
                                content, text, {
                                    'file_type': 'supercollider_class',
                                    'file_path': sc_file,
                                    'suite': 'superdirt'
                                })
            time.sleep(self.delay)
    
    def crawl_supercollider_docs(self):
        """Crawl relevant SuperCollider documentation."""
        print("Crawling SuperCollider documentation...")
        
        base_url = self.sources['supercollider_docs']
        
        for doc_path in tqdm(self.sc_doc_paths, desc="SC Docs"):
            url = urljoin(base_url, doc_path)
            raw_html, cleaned_text = self.fetch_page(url)
            
            if raw_html:
                safe_name = doc_path.replace('/', '_').replace('.html', '')
                self.save_content('supercollider', safe_name, url, raw_html, cleaned_text, {
                    'doc_type': 'supercollider_reference',
                    'path': doc_path,
                    'suite': 'supercollider'
                })
            
            time.sleep(self.delay)
    
    def crawl_tidalcycles_docs(self):
        """Crawl TidalCycles documentation for SuperDirt integration."""
        print("Crawling TidalCycles documentation...")
        
        # Key TidalCycles pages related to SuperDirt
        tidal_paths = [
            'reference/audio_effects/',
            'reference/synthesizers/',
            'reference/samples/',
            'patternlib/tutorials/superdirt/',
            'configuration/MIDIOSC/superdirt/',
        ]
        
        base_url = self.sources['tidalcycles_docs']
        
        for path in tqdm(tidal_paths, desc="Tidal Docs"):
            url = urljoin(base_url, path)
            raw_html, cleaned_text = self.fetch_page(url)
            
            if raw_html:
                safe_name = path.replace('/', '_').strip('_')
                self.save_content('tidalcycles', safe_name, url, raw_html, cleaned_text, {
                    'doc_type': 'tidalcycles_reference',
                    'path': path,
                    'suite': 'tidalcycles'
                })
            
            time.sleep(self.delay)
    
    def crawl_sample_info(self):
        """Crawl SuperDirt sample information."""
        print("Crawling SuperDirt sample information...")
        
        # Get samples directory listing
        samples_content, samples_text = self.fetch_github_content('samples')
        if samples_content:
            self.save_content('samples', 'directory_listing',
                            f"{self.sources['superdirt_samples']}",
                            samples_content, samples_text, {
                                'content_type': 'sample_directory',
                                'suite': 'superdirt'
                            })
    
    def run_full_crawl(self):
        """Run complete SuperCollider/SuperDirt documentation crawl."""
        self.setup_output_dirs()
        
        self.crawl_superdirt_github()
        self.crawl_supercollider_docs()
        self.crawl_tidalcycles_docs()
        self.crawl_sample_info()
        
        print(f"SuperCollider/SuperDirt crawl completed. Output saved to {self.output_dir}")


def main():
    parser = argparse.ArgumentParser(description='Crawl SuperCollider and SuperDirt documentation')
    parser.add_argument('--out', required=True, help='Output directory')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between requests')
    
    args = parser.parse_args()
    
    crawler = SuperColliderCrawler(args.out, args.delay)
    crawler.run_full_crawl()


if __name__ == '__main__':
    main()