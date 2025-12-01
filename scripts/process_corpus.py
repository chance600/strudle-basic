#!/usr/bin/env python3
"""
Comprehensive Corpus Processing Pipeline
Processes raw documentation and transcripts into structured, searchable chunks
with code-aware parsing, function extraction, and schema validation.
"""

import os
import json
import re
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass, asdict
from datetime import datetime
import argparse
from tqdm import tqdm
import html
from bs4 import BeautifulSoup

@dataclass
class CodeFunction:
    """Represents a code function or operator"""
    name: str
    signature: str
    description: str
    parameters: List[Dict[str, Any]]
    examples: List[str]
    category: str
    source_type: str  # 'strudel', 'hydra', 'supercollider', etc.
    source_file: str
    line_number: Optional[int] = None

@dataclass
class ProcessedChunk:
    """Represents a processed document chunk"""
    chunk_id: str
    content: str
    content_type: str  # 'text', 'code', 'mixed'
    source_type: str  # 'strudel', 'hydra', 'supercollider', 'youtube'
    source_file: str
    metadata: Dict[str, Any]
    functions: List[CodeFunction]
    keywords: List[str]
    chunk_index: int
    total_chunks: int
    processing_timestamp: str

class CorpusProcessor:
    """Comprehensive corpus processing pipeline"""
    
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create output subdirectories
        (self.output_dir / "chunks").mkdir(exist_ok=True)
        (self.output_dir / "functions").mkdir(exist_ok=True)
        (self.output_dir / "schemas").mkdir(exist_ok=True)
        (self.output_dir / "indexes").mkdir(exist_ok=True)
        
        # Processing statistics
        self.stats = {
            'files_processed': 0,
            'chunks_created': 0,
            'functions_extracted': 0,
            'errors': 0,
            'by_source_type': {}
        }
        
        # Code patterns for different languages
        self.code_patterns = {
            'strudel': [
                r'(?:sound|s|n|note|freq|gain|pan|delay|reverb|filter|lpf|hpf|bpf)\s*\([^)]*\)',
                r'(?:stack|seq|cat|fast|slow|every|sometimes|often|rarely|jux|spread|euclid|swing|degrade|degradeBy)\s*\([^)]*\)',
                r'(?:sine|saw|square|tri|noise)\s*\([^)]*\)',
                r'(?:scale|chord|arp)\s*\([^)]*\)',
                r'\$:\s*["\'][^"\']*["\']',  # Strudel patterns
                r'(?:mini|repl)\s*\([^)]*\)',
                # Quoted pattern tokens inside functions or standalone
                r'["\']\[[^\]"\']+\]["\']',
                # stack(...) with one or more quoted pattern arguments
                r'stack\s*\(\s*(?:["\'][^"\']+["\']\s*(?:,\s*["\'][^"\']+["\']\s*)*)\)'
            ],
            'hydra': [
                r'(?:osc|noise|voronoi|shape|gradient)\s*\([^)]*\)',
                r'(?:rotate|scale|pixelate|kaleid|scroll)\s*\([^)]*\)',
                r'(?:mult|add|sub|mask|blend)\s*\([^)]*\)',
                r'(?:out|render|src)\s*\([^)]*\)',
                r'(?:setResolution|fps|time|mouse)\s*\([^)]*\)'
            ],
            'supercollider': [
                r'(?:SynthDef|Synth|Pbind|Pdef|Tdef)\s*\([^)]*\)',
                r'(?:SinOsc|Saw|Pulse|WhiteNoise|PinkNoise)\s*\([^)]*\)',
                r'(?:RLPF|RHPF|BPF|Resonz|Formant)\s*\([^)]*\)',
                r'(?:Env|EnvGen|Line|XLine)\s*\([^)]*\)',
                r'(?:Out|In|Mix|Pan2|Splay)\s*\([^)]*\)',
                r'~\w+\s*=\s*\{[^}]*\}',  # Function definitions
                r'(?:play|stop|free|set)\s*\([^)]*\)'
            ]
        }

        # Curated Strudel operator whitelist (derived from public docs)
        self.strudel_operators: Set[str] = set([
            'slow', 'fast', 'stack', 'seq', 'cat', 'hurry', 'spread', 'euclid',
            'n', 'note', 's', 'sound', 'gain', 'cut', 'pan', 'shape', 'swing',
            'every', 'sometimes', 'often', 'rarely', 'degrade', 'scale', 'chord',
            'arp', 'arpeggiate', 'mini', 'repl', 'jux'
        ])
        
        # Keywords for each domain
        self.domain_keywords = {
            'strudel': [
                'pattern', 'sequence', 'rhythm', 'melody', 'harmony', 'scale', 'chord',
                'sample', 'synth', 'sound', 'note', 'frequency', 'gain', 'pan',
                'delay', 'reverb', 'filter', 'envelope', 'lfo', 'modulation',
                'stack', 'cat', 'fast', 'slow', 'every', 'sometimes', 'often', 'rarely',
                'euclidean', 'polyrhythm', 'polymetric', 'cycle', 'mini', 'repl'
            ],
            'hydra': [
                'visual', 'synthesis', 'shader', 'glsl', 'texture', 'geometry',
                'oscillator', 'noise', 'voronoi', 'shape', 'gradient', 'feedback',
                'rotate', 'scale', 'pixelate', 'kaleid', 'scroll', 'modulate',
                'mult', 'add', 'sub', 'mask', 'blend', 'diff', 'layer',
                'webcam', 'video', 'canvas', 'p5js', 'threejs', 'output', 'render'
            ],
            'supercollider': [
                'audio', 'synthesis', 'dsp', 'signal', 'ugen', 'synthdef', 'synth',
                'oscillator', 'filter', 'envelope', 'amplitude', 'frequency', 'phase',
                'sample', 'buffer', 'bus', 'group', 'node', 'server', 'scsynth',
                'pattern', 'pbind', 'pdef', 'tdef', 'event', 'stream', 'routine',
                'midi', 'osc', 'superdirt', 'tidal', 'live coding', 'algorithmic'
            ],
            'youtube': [
                'tutorial', 'lesson', 'example', 'demonstration', 'explanation',
                'beginner', 'advanced', 'technique', 'method', 'approach',
                'performance', 'live coding', 'improvisation', 'composition'
            ]
        }
    
    def detect_source_type(self, file_path: Path) -> str:
        """Detect the source type from file path"""
        path_str = str(file_path).lower()
        
        if 'strudel' in path_str:
            return 'strudel'
        elif 'hydra' in path_str:
            return 'hydra'
        elif 'supercollider' in path_str or 'superdirt' in path_str:
            return 'supercollider'
        elif 'youtube' in path_str:
            return 'youtube'
        elif 'tidalcycles' in path_str or 'tidal' in path_str:
            return 'tidalcycles'
        else:
            return 'unknown'
    
    def extract_text_from_html(self, html_content: str) -> str:
        """Extract clean text from HTML content"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text and clean it up
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)

            # Additionally capture code/pre blocks and append as fenced code
            code_segments = []
            for pre in soup.find_all(['pre', 'code']):
                seg = pre.get_text("\n").strip()
                if seg and len(seg) > 10:
                    # Default to strudel fence; downstream detection also supports javascript/js
                    code_segments.append(f"```strudel\n{seg}\n```")
            if code_segments:
                text = text + "\n\n" + "\n\n".join(code_segments)
            
            return text
        except Exception as e:
            print(f"Error extracting text from HTML: {e}")
            return html_content
    
    def extract_code_blocks(self, content: str, source_type: str) -> List[Tuple[str, int, int]]:
        """Extract code blocks from content"""
        code_blocks = []
        
        # Look for markdown code blocks
        code_block_pattern = r'```(?:strudel|tidal|javascript|js|supercollider|sc|glsl)?\s*\n(.*?)\n```'
        for match in re.finditer(code_block_pattern, content, re.DOTALL | re.IGNORECASE):
            start_pos = match.start()
            end_pos = match.end()
            code_content = match.group(1).strip()
            if code_content:
                code_blocks.append((code_content, start_pos, end_pos))
        
        # Look for inline code patterns specific to each language
        if source_type in self.code_patterns:
            for pattern in self.code_patterns[source_type]:
                for match in re.finditer(pattern, content, re.IGNORECASE):
                    start_pos = match.start()
                    end_pos = match.end()
                    code_content = match.group(0).strip()
                    if code_content and len(code_content) > 5:  # Filter out very short matches
                        code_blocks.append((code_content, start_pos, end_pos))
        
        return code_blocks
    
    def extract_functions(self, content: str, source_type: str, source_file: str) -> List[CodeFunction]:
        """Extract function definitions and documentation"""
        functions = []
        
        # Function extraction patterns by language
        function_patterns = {
            'strudel': [
                r'(?:function\s+|const\s+|let\s+)(\w+)\s*(?:=\s*)?(?:\([^)]*\))?\s*(?:=>)?\s*\{',
                r'(\w+)\s*:\s*(?:function\s*)?\([^)]*\)\s*(?:=>)?\s*\{',
                r'\.(\w+)\s*\([^)]*\)',  # Method calls
                r'(\w+)\s*\([^)]*\)',    # Bare DSL calls like slow(2), stack(...)
            ],
            'hydra': [
                r'(?:function\s+|const\s+|let\s+)(\w+)\s*(?:=\s*)?(?:\([^)]*\))?\s*(?:=>)?\s*\{',
                r'(\w+)\s*\([^)]*\)',  # Function calls
                r'\.(\w+)\s*\([^)]*\)',  # Chain method calls like .kaleidoscope(...)
            ],
            'supercollider': [
                r'(\w+)\s*\{\s*(?:arg\s+[^;]*;)?',  # Function definitions
                r'~(\w+)\s*=\s*\{',  # Environment variable functions
                r'SynthDef\s*\(\s*["\'](\w+)["\']',  # SynthDef names
                r'Pdef\s*\(\s*["\'](\w+)["\']',  # Pattern definitions
            ]
        }
        
        if source_type not in function_patterns:
            return functions
        
        for pattern in function_patterns[source_type]:
            for match in re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE):
                function_name = match.group(1)
                # Strudel whitelist gating to reduce false positives
                if source_type == 'strudel':
                    if function_name and function_name.lower() not in self.strudel_operators:
                        ctx_start = max(0, match.start() - 120)
                        ctx_end = min(len(content), match.end() + 120)
                        local_ctx = content[ctx_start:ctx_end]
                        if not re.search(r'(Strudel|Tidal|\$:\s*["\"][^"\"]*["\"])', local_ctx, re.IGNORECASE):
                            continue
                
                # Extract context around the function
                start_pos = max(0, match.start() - 200)
                end_pos = min(len(content), match.end() + 500)
                context = content[start_pos:end_pos]
                
                # Try to extract description from nearby comments
                description = self.extract_function_description(context, match.start() - start_pos)
                
                # Create function object
                func = CodeFunction(
                    name=function_name,
                    signature=match.group(0),
                    description=description,
                    parameters=[],  # TODO: Parse parameters
                    examples=[],    # TODO: Extract examples
                    category=source_type,
                    source_type=source_type,
                    source_file=source_file,
                    line_number=content[:match.start()].count('\n') + 1
                )
                
                functions.append(func)
        
        return functions
    
    def extract_function_description(self, context: str, function_pos: int) -> str:
        """Extract function description from comments"""
        # Look for comments before the function
        lines = context[:function_pos].split('\n')
        description_lines = []
        
        for line in reversed(lines[-5:]):  # Look at last 5 lines before function
            line = line.strip()
            if line.startswith('//') or line.startswith('*') or line.startswith('/*'):
                # Clean up comment markers
                clean_line = re.sub(r'^[/*\s]*', '', line).strip()
                if clean_line:
                    description_lines.insert(0, clean_line)
            elif line and not line.startswith('//'):
                break
        
        return ' '.join(description_lines) if description_lines else "No description available"
    
    def extract_keywords(self, content: str, source_type: str) -> List[str]:
        """Extract relevant keywords from content"""
        keywords = set()
        content_lower = content.lower()
        
        # Add domain-specific keywords that appear in content
        if source_type in self.domain_keywords:
            for keyword in self.domain_keywords[source_type]:
                if keyword.lower() in content_lower:
                    keywords.add(keyword)
        
        # Extract technical terms (capitalized words, function names, etc.)
        technical_terms = re.findall(r'\b[A-Z][a-zA-Z]+\b', content)
        for term in technical_terms:
            if len(term) > 3 and term.lower() not in ['the', 'and', 'for', 'with']:
                keywords.add(term.lower())
        
        return list(keywords)[:20]  # Limit to top 20 keywords
    
    def chunk_content(self, content: str, max_chunk_size: int = 1000, overlap: int = 100) -> List[str]:
        """Split content into overlapping chunks"""
        if len(content) <= max_chunk_size:
            return [content]
        
        chunks = []
        start = 0
        
        while start < len(content):
            end = start + max_chunk_size
            
            # Try to break at sentence boundaries
            if end < len(content):
                # Look for sentence endings within the last 200 characters
                sentence_end = content.rfind('.', start + max_chunk_size - 200, end)
                if sentence_end > start:
                    end = sentence_end + 1
                else:
                    # Fall back to word boundaries
                    word_end = content.rfind(' ', start + max_chunk_size - 100, end)
                    if word_end > start:
                        end = word_end
            
            chunk = content[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap
        
        return chunks

    def _should_skip_file(self, file_path: Path) -> bool:
        """Filter out files we don't want to process (e.g., Strudel meta JSON)."""
        p = str(file_path).lower()
        # Skip Strudel meta JSON which only contains URL/timestamp
        if "/strudel_docs/" in p and "/meta/" in p and file_path.suffix == ".json":
            return True
        # Skip hidden or temporary files
        if any(part.startswith(".") for part in file_path.parts):
            return True
        return False

    def _gather_input_files(self) -> List[Path]:
        """Gather JSON, HTML, and TXT files from the input directory, excluding meta JSON."""
        candidates: List[Path] = []
        for pattern in ("*.json", "*.html", "*.txt"):
            candidates.extend(self.input_dir.rglob(pattern))
        files = [p for p in candidates if not self._should_skip_file(p)]
        return files
    
    def process_file(self, file_path: Path) -> List[ProcessedChunk]:
        """Process a single file into chunks"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                try:
                    data = json.load(f)
                except Exception:
                    # Fall back: treat as plain text if JSON is invalid
                    text = f.read()
                    # If this is an HTML file, extract readable text and code blocks
                    if file_path.suffix.lower() in {'.html', '.htm'}:
                        extracted = self.extract_text_from_html(text)
                        data = {'content': extracted}
                    else:
                        data = {'content': text}
            
            source_type = self.detect_source_type(file_path)
            chunks = []
            
            # Extract content based on file structure
            if 'content' in data:
                content = data['content']
            elif 'html_content' in data:
                content = self.extract_text_from_html(data['html_content'])
            elif 'transcript' in data:
                # YouTube transcript
                transcript_items = data['transcript']
                content = ' '.join(item.get('text', '') for item in transcript_items)
            elif 'segments' in data and isinstance(data['segments'], list):
                # Alternate transcript format
                content = ' '.join(seg.get('text', '') for seg in data['segments'])
            else:
                # Try to extract from any text fields
                content = str(data)
            
            if not content or len(content.strip()) < 50:
                return chunks
            
            # Clean content
            content = html.unescape(content)
            content = re.sub(r'\s+', ' ', content).strip()
            
            # Extract functions
            functions = self.extract_functions(content, source_type, str(file_path))
            
            # Extract keywords
            keywords = self.extract_keywords(content, source_type)
            
            # Create chunks
            content_chunks = self.chunk_content(content)
            
            for i, chunk_content in enumerate(content_chunks):
                chunk_id = hashlib.md5(f"{file_path}_{i}_{chunk_content[:100]}".encode()).hexdigest()
                
                # Determine content type
                code_blocks = self.extract_code_blocks(chunk_content, source_type)
                if code_blocks:
                    content_type = 'mixed' if len(chunk_content) > sum(len(block[0]) for block in code_blocks) * 2 else 'code'
                else:
                    content_type = 'text'
                
                # Build code_blocks metadata as a list of structured entries
                cb_meta = []
                if code_blocks:
                    default_lang = None
                    if source_type == 'supercollider':
                        default_lang = 'supercollider'
                    elif source_type in ('hydra', 'strudel'):
                        default_lang = 'javascript'
                    for cb_content, cb_start, cb_end in code_blocks:
                        cb_meta.append({
                            'language': default_lang,
                            'start': cb_start,
                            'end': cb_end,
                            'content': cb_content[:1000]  # cap to reasonable length
                        })

                chunk = ProcessedChunk(
                    chunk_id=chunk_id,
                    content=chunk_content,
                    content_type=content_type,
                    source_type=source_type,
                    source_file=str(file_path),
                    metadata={
                        'original_data': {k: v for k, v in data.items() if k not in ['content', 'html_content', 'transcript']},
                        'file_size': len(content),
                        'code_blocks': cb_meta,
                        'has_examples': 'example' in chunk_content.lower() or 'demo' in chunk_content.lower()
                    },
                    functions=functions if i == 0 else [],  # Only include functions in first chunk
                    keywords=keywords,
                    chunk_index=i,
                    total_chunks=len(content_chunks),
                    processing_timestamp=datetime.now().isoformat()
                )
                
                chunks.append(chunk)
            
            return chunks
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            self.stats['errors'] += 1
            return []

    def process_file_from_content(self, file_path: Path, data: Dict[str, Any]) -> List[ProcessedChunk]:
        """Process non-JSON files given prepared content data."""
        try:
            source_type = self.detect_source_type(file_path)
            content = data.get('content', '')
            if not content or len(content.strip()) < 50:
                return []
            content = html.unescape(content)
            content = re.sub(r'\s+', ' ', content).strip()
            
            functions = self.extract_functions(content, source_type, str(file_path))
            keywords = self.extract_keywords(content, source_type)
            content_chunks = self.chunk_content(content)
            
            chunks: List[ProcessedChunk] = []
            for i, chunk_content in enumerate(content_chunks):
                chunk_id = hashlib.md5(f"{file_path}_{i}_{chunk_content[:100]}".encode()).hexdigest()
                code_blocks = self.extract_code_blocks(chunk_content, source_type)
                if code_blocks:
                    content_type = 'mixed' if len(chunk_content) > sum(len(block[0]) for block in code_blocks) * 2 else 'code'
                else:
                    content_type = 'text'
                # Build code_blocks metadata as a list of structured entries
                cb_meta = []
                if code_blocks:
                    default_lang = None
                    if source_type == 'supercollider':
                        default_lang = 'supercollider'
                    elif source_type in ('hydra', 'strudel'):
                        default_lang = 'javascript'
                    for cb_content, cb_start, cb_end in code_blocks:
                        cb_meta.append({
                            'language': default_lang,
                            'start': cb_start,
                            'end': cb_end,
                            'content': cb_content[:1000]
                        })

                chunk = ProcessedChunk(
                    chunk_id=chunk_id,
                    content=chunk_content,
                    content_type=content_type,
                    source_type=source_type,
                    source_file=str(file_path),
                    metadata={
                        'original_data': {k: v for k, v in data.items() if k != 'content'},
                        'file_size': len(content),
                        'code_blocks': cb_meta,
                        'has_examples': 'example' in chunk_content.lower() or 'demo' in chunk_content.lower()
                    },
                    functions=functions if i == 0 else [],
                    keywords=keywords,
                    chunk_index=i,
                    total_chunks=len(content_chunks),
                    processing_timestamp=datetime.now().isoformat()
                )
                chunks.append(chunk)
            return chunks
        except Exception as e:
            print(f"Error processing (non-json) {file_path}: {e}")
            self.stats['errors'] += 1
            return []
    
    def save_chunk(self, chunk: ProcessedChunk):
        """Save a processed chunk to disk"""
        chunk_file = self.output_dir / "chunks" / f"{chunk.chunk_id}.json"
        
        with open(chunk_file, 'w', encoding='utf-8') as f:
            json.dump(asdict(chunk), f, indent=2, ensure_ascii=False)
    
    def save_functions(self, functions: List[CodeFunction]):
        """Save extracted functions to a catalog"""
        if not functions:
            return
        
        functions_file = self.output_dir / "functions" / "function_catalog.json"
        
        # Load existing functions if file exists
        existing_functions = []
        if functions_file.exists():
            try:
                with open(functions_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
                    existing_functions = existing_data.get('functions', [])
            except Exception as e:
                print(f"Error loading existing functions: {e}")
        
        # Add new functions
        all_functions = existing_functions + [asdict(func) for func in functions]
        
        # Remove duplicates based on name and source
        seen = set()
        unique_functions = []
        for func in all_functions:
            key = (func['name'], func['source_type'], func['source_file'])
            if key not in seen:
                seen.add(key)
                unique_functions.append(func)
        
        # Save updated catalog
        catalog_data = {
            'functions': unique_functions,
            'total_functions': len(unique_functions),
            'by_source_type': {},
            'last_updated': datetime.now().isoformat()
        }
        
        # Calculate statistics
        for func in unique_functions:
            source_type = func['source_type']
            catalog_data['by_source_type'][source_type] = catalog_data['by_source_type'].get(source_type, 0) + 1
        
        with open(functions_file, 'w', encoding='utf-8') as f:
            json.dump(catalog_data, f, indent=2, ensure_ascii=False)
    
    def create_index(self, chunks: List[ProcessedChunk]):
        """Create searchable indexes"""
        # Create content index
        content_index = {
            'chunks': [
                {
                    'chunk_id': chunk.chunk_id,
                    'source_type': chunk.source_type,
                    'content_type': chunk.content_type,
                    'keywords': chunk.keywords,
                    'content_preview': chunk.content[:200] + '...' if len(chunk.content) > 200 else chunk.content,
                    'source_file': chunk.source_file,
                    'metadata': chunk.metadata
                }
                for chunk in chunks
            ],
            'total_chunks': len(chunks),
            'by_source_type': {},
            'by_content_type': {},
            'created': datetime.now().isoformat()
        }
        
        # Calculate statistics
        for chunk in chunks:
            source_type = chunk.source_type
            content_type = chunk.content_type
            
            content_index['by_source_type'][source_type] = content_index['by_source_type'].get(source_type, 0) + 1
            content_index['by_content_type'][content_type] = content_index['by_content_type'].get(content_type, 0) + 1
        
        # Save index
        index_file = self.output_dir / "indexes" / "content_index.json"
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(content_index, f, indent=2, ensure_ascii=False)
        
        # Create keyword index
        keyword_index = {}
        for chunk in chunks:
            for keyword in chunk.keywords:
                if keyword not in keyword_index:
                    keyword_index[keyword] = []
                keyword_index[keyword].append({
                    'chunk_id': chunk.chunk_id,
                    'source_type': chunk.source_type,
                    'relevance': chunk.keywords.count(keyword)
                })
        
        keyword_index_file = self.output_dir / "indexes" / "keyword_index.json"
        with open(keyword_index_file, 'w', encoding='utf-8') as f:
            json.dump(keyword_index, f, indent=2, ensure_ascii=False)
    
    def process_corpus(self) -> Dict[str, Any]:
        """Process the entire corpus"""
        print("Starting corpus processing...")
        
        # Gather input files across formats
        input_files = self._gather_input_files()
        print(f"Found {len(input_files)} files to process (json/html/txt)")
        
        all_chunks = []
        all_functions = []
        
        # Process files with progress bar
        for file_path in tqdm(input_files, desc="Processing files"):
            # Handle HTML/TXT separately
            if file_path.suffix.lower() in [".html", ".txt"]:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        raw_text = f.read()
                    if file_path.suffix.lower() == ".html":
                        content_text = self.extract_text_from_html(raw_text)
                    else:
                        content_text = raw_text
                    pseudo_data = {
                        'content': content_text,
                        'format': file_path.suffix.lower()
                    }
                    chunks = self.process_file_from_content(file_path, pseudo_data)
                except Exception as e:
                    print(f"Error pre-processing {file_path}: {e}")
                    chunks = []
            else:
                chunks = self.process_file(file_path)
            
            if chunks:
                self.stats['files_processed'] += 1
                self.stats['chunks_created'] += len(chunks)
                
                # Update source type statistics
                source_type = chunks[0].source_type
                self.stats['by_source_type'][source_type] = self.stats['by_source_type'].get(source_type, 0) + 1
                
                # Save chunks
                for chunk in chunks:
                    self.save_chunk(chunk)
                    all_chunks.append(chunk)
                
                # Collect functions
                for chunk in chunks:
                    all_functions.extend(chunk.functions)
        
        # Save function catalog
        if all_functions:
            self.save_functions(all_functions)
            self.stats['functions_extracted'] = len(all_functions)
        
        # Create indexes
        if all_chunks:
            self.create_index(all_chunks)
        
        # Save processing statistics
        stats_file = self.output_dir / "processing_stats.json"
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(self.stats, f, indent=2, ensure_ascii=False)
        
        print(f"\nProcessing completed:")
        print(f"  Files processed: {self.stats['files_processed']}")
        print(f"  Chunks created: {self.stats['chunks_created']}")
        print(f"  Functions extracted: {self.stats['functions_extracted']}")
        print(f"  Errors: {self.stats['errors']}")
        print(f"  By source type: {self.stats['by_source_type']}")
        
        return self.stats

def main():
    parser = argparse.ArgumentParser(description='Process corpus into structured chunks')
    parser.add_argument('--input', default='data/raw', help='Input directory with raw data')
    parser.add_argument('--output', default='data/processed', help='Output directory for processed data')
    
    args = parser.parse_args()
    
    processor = CorpusProcessor(args.input, args.output)
    stats = processor.process_corpus()
    
    print(f"\nCorpus processing completed. Output saved to {args.output}")

if __name__ == "__main__":
    main()