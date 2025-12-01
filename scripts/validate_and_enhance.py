#!/usr/bin/env python3
"""
Schema Validation and Enhancement System
Validates processed corpus and enhances function extraction
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, asdict
from datetime import datetime
import argparse
from tqdm import tqdm
from collections import defaultdict

@dataclass
class ValidationResult:
    """Result of schema validation"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    stats: Dict[str, Any]

class SchemaValidator:
    """Validates and enhances processed corpus"""
    
    def __init__(self, processed_dir: str):
        self.processed_dir = Path(processed_dir)
        self.validation_results = []
        
        # Expected schema for processed chunks
        self.chunk_schema = {
            'required_fields': [
                'chunk_id', 'content', 'content_type', 'source_type', 
                'source_file', 'metadata', 'functions', 'keywords',
                'chunk_index', 'total_chunks', 'processing_timestamp'
            ],
            'content_types': ['text', 'code', 'mixed'],
            'source_types': ['strudel', 'hydra', 'supercollider', 'youtube', 'tidalcycles']
        }

        # Curated Strudel operator/function whitelist derived from authentic docs
        # Extended with common audio/param ops frequently referenced in Strudel guides
        self.strudel_operators: Set[str] = set([
            'slow', 'fast', 'stack', 'seq', 'cat', 'hurry', 'spread', 'euclid',
            'n', 'note', 'sound', 's', 'gain', 'cut', 'pan', 'shape', 'swing',
            'every', 'sometimes', 'often', 'rarely', 'degrade', 'scale', 'chord',
            'arp', 'arpeggiate', 'mini', 'repl', 'jux',
            # common parameter/effect ops
            'freq', 'delay', 'reverb', 'filter', 'lpf', 'hpf', 'bpf'
        ])
        
        # Enhanced function patterns
        self.enhanced_patterns = {
            'strudel': {
                'functions': [
                    r'(?:export\s+)?(?:const\s+|let\s+|var\s+)?(\w+)\s*=\s*(?:\([^)]*\)\s*=>|\{)',
                    r'function\s+(\w+)\s*\([^)]*\)',
                    r'(\w+)\s*:\s*(?:function\s*)?\([^)]*\)\s*\{',
                    r'\.(\w+)\s*\([^)]*\)',  # Method calls
                    r'\b([a-z][a-z_]{1,20})\b\s*(?=[(\"\"])'  # DSL tokens inside code
                ],
                'operators': [
                    r'(sound|s|n|note|freq|gain|pan|delay|reverb|filter|lpf|hpf|bpf)',
                    r'(stack|seq|cat|fast|slow|every|sometimes|often|rarely|jux|hurry|spread|euclid|degrade|degradeBy)',
                    r'(sine|saw|square|tri|noise|sawtooth|triangle)',
                    r'(scale|chord|arp|arpeggiate)',
                    r'(mini|repl|samples|bank)'
                ],
                'symbols': [
                    r'(\|>)', r'(<\|)', r'(~>)', r'(>>)', r'(<>)'
                ],
                'patterns': [
                    r'\$:\s*["\'][^"\']*["\']',  # Strudel patterns
                    r'["\'][x\-\.o\*\+\s]+["\']',  # Rhythm patterns
                    r'["\']\[[^\]"\']+\]["\']',     # Bracketed pattern tokens in quotes
                    r'stack\s*\(\s*(?:["\'][^"\']+["\']\s*(?:,\s*["\'][^"\']+["\']\s*)*)\)'  # stack(...) with quoted args
                ]
            },
            'hydra': {
                'functions': [
                    r'(?:const\s+|let\s+)?(\w+)\s*=\s*(?:\([^)]*\)\s*=>|\{)',
                    r'function\s+(\w+)\s*\([^)]*\)',
                    # Direct calls found in standalone examples
                    r'(\w+)\s*\([^)]*\)',
                ],
                # Recognize chain methods like .kaleidoscope(...), .rotate(...), etc.
                'methods': [
                    r'\.(\w+)\s*\([^)]*\)'
                ],
                'operators': [
                    r'(osc|noise|voronoi|shape|gradient|solid)',
                    r'(rotate|scale|pixelate|kaleidoscope|kaleid|scroll|modulate)',
                    r'(mult|add|sub|mask|blend|diff|layer)',
                    r'(out|render|src|o0|o1|o2|o3)',
                    r'(setResolution|fps|time|mouse|audio)'
                ],
                'shaders': [
                    r'(vec2|vec3|vec4|float|int|bool)',
                    r'(sin|cos|tan|abs|floor|ceil|fract|mod)',
                    r'(texture2D|gl_FragCoord|gl_FragColor)'
                ]
            },
            'supercollider': {
                'functions': [
                    r'(\w+)\s*\{\s*(?:arg\s+[^;]*;)?',  # Function definitions
                    r'~(\w+)\s*=\s*\{',  # Environment variable functions
                    r'(\w+)\s*=\s*\{[^}]*\}',  # Simple assignments
                ],
                'classes': [
                    r'(SynthDef|Synth|Pbind|Pdef|Tdef|Ppar|Pseq|Prand)',
                    r'(SinOsc|Saw|Pulse|WhiteNoise|PinkNoise|BrownNoise)',
                    r'(RLPF|RHPF|BPF|Resonz|Formant|MoogFF)',
                    r'(Env|EnvGen|Line|XLine|Decay|Decay2)',
                    r'(Out|In|Mix|Pan2|Splay|Balance2)',
                    r'(Server|Group|Bus|Buffer|SynthDesc)'
                ],
                'methods': [
                    r'\.(\w+)\s*\([^)]*\)',  # Method calls
                    r'(\w+)\s*\([^)]*\)',   # Function calls
                ]
            }
        }
    
    def validate_chunk_schema(self, chunk_data: Dict[str, Any], chunk_file: Path) -> ValidationResult:
        """Validate a single chunk against schema"""
        errors = []
        warnings = []
        stats = {}
        
        # Check required fields
        for field in self.chunk_schema['required_fields']:
            if field not in chunk_data:
                errors.append(f"Missing required field: {field}")
        
        # Validate content_type
        if 'content_type' in chunk_data:
            if chunk_data['content_type'] not in self.chunk_schema['content_types']:
                errors.append(f"Invalid content_type: {chunk_data['content_type']}")
        
        # Validate source_type
        if 'source_type' in chunk_data:
            if chunk_data['source_type'] not in self.chunk_schema['source_types']:
                warnings.append(f"Unknown source_type: {chunk_data['source_type']}")
        
        # Check content quality
        if 'content' in chunk_data:
            content = chunk_data['content']
            if len(content.strip()) < 10:
                warnings.append("Content is very short")
            
            # Check for metadata-only content (not actual documentation)
            if content.startswith("{'url':") or content.startswith('{"url":'):
                warnings.append("Content appears to be metadata only")
        
        # Validate functions list
        if 'functions' in chunk_data:
            if not isinstance(chunk_data['functions'], list):
                errors.append("Functions field must be a list")
        
        # Validate keywords
        if 'keywords' in chunk_data:
            if not isinstance(chunk_data['keywords'], list):
                errors.append("Keywords field must be a list")
        
        code_blocks_meta = chunk_data.get('metadata', {}).get('code_blocks', [])
        if isinstance(code_blocks_meta, int):
            has_code_blocks = code_blocks_meta > 0
        elif isinstance(code_blocks_meta, list):
            has_code_blocks = len(code_blocks_meta) > 0
        else:
            has_code_blocks = False

        stats = {
            'content_length': len(chunk_data.get('content', '')),
            'function_count': len(chunk_data.get('functions', [])),
            'keyword_count': len(chunk_data.get('keywords', [])),
            'has_code_blocks': has_code_blocks
        }
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            stats=stats
        )
    
    def extract_enhanced_functions(self, content: str, source_type: str) -> List[Dict[str, Any]]:
        """Enhanced function extraction with better patterns"""
        functions = []
        
        if source_type not in self.enhanced_patterns:
            return functions
        
        patterns = self.enhanced_patterns[source_type]

        # Prefer fenced Strudel/Tidal/JS code blocks to reduce false positives
        fenced_blocks: List[str] = []
        if source_type == 'strudel':
            for m in re.finditer(r'```(?:strudel|tidal|javascript|js)\s*\n(.*?)\n```', content, re.DOTALL | re.IGNORECASE):
                block = m.group(1)
                if block and len(block) > 5:
                    fenced_blocks.append(block)
            if not fenced_blocks:
                # Fall back to generic fences when DSL tokens are present
                for m in re.finditer(r'```\s*\n(.*?)\n```', content, re.DOTALL | re.IGNORECASE):
                    block = m.group(1)
                    if block and len(block) > 5 and re.search(r'(\$:\s*["\"][^"\"]+["\"]|\bstack\s*\(|\bseq\s*\(|\bcat\s*\(|\bs\s*\(|\bsound\s*\()', block, re.IGNORECASE):
                        fenced_blocks.append(block)
        
        # Extract functions (prefer fenced blocks for Strudel)
        if 'functions' in patterns:
            for pattern in patterns['functions']:
                if source_type == 'strudel' and fenced_blocks:
                    for block in fenced_blocks:
                        for match in re.finditer(pattern, block, re.IGNORECASE | re.MULTILINE):
                            if match.groups():
                                function_name = match.group(1)
                                if function_name and len(function_name) > 0:
                                    # Strudel gating: include only whitelist or local DSL context
                                    name_l = function_name.lower()
                                    ctx_start = max(0, match.start() - 80)
                                    ctx_end = min(len(block), match.end() + 80)
                                    local_ctx = block[ctx_start:ctx_end]
                                    has_dsl_ctx = bool(re.search(r'(\$:\s*["\'][^"\']+["\']|\[[~\.ox\-\s]+\]|stack|seq|cat|s\s*\(|sound\s*\()', local_ctx, re.IGNORECASE))
                                    if name_l in self.strudel_operators or has_dsl_ctx:
                                        functions.append({
                                            'name': function_name,
                                            'type': 'function',
                                            'signature': match.group(0),
                                            'category': source_type,
                                            'line_number': 1
                                        })
                else:
                    for match in re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE):
                        if match.groups():
                            function_name = match.group(1)
                            if function_name and len(function_name) > 1:
                                if source_type == 'strudel':
                                    name_l = function_name.lower()
                                    ctx_start = max(0, match.start() - 80)
                                    ctx_end = min(len(content), match.end() + 80)
                                    local_ctx = content[ctx_start:ctx_end]
                                    has_dsl_ctx = bool(re.search(r'(\$:\s*["\'][^"\']+["\']|\[[~\.ox\-\s]+\]|stack|seq|cat|s\s*\(|sound\s*\()', local_ctx, re.IGNORECASE))
                                    if not (name_l in self.strudel_operators or has_dsl_ctx):
                                        continue
                                functions.append({
                                    'name': function_name,
                                    'type': 'function',
                                    'signature': match.group(0),
                                    'category': source_type,
                                    'line_number': content[:match.start()].count('\n') + 1
                                })
        
        # Extract operators/classes/symbols/patterns
        for category in ['operators', 'classes', 'methods', 'shaders', 'patterns', 'symbols']:
            if category in patterns:
                for pattern in patterns[category]:
                    if source_type == 'strudel' and fenced_blocks:
                        for block in fenced_blocks:
                            for match in re.finditer(pattern, block, re.IGNORECASE):
                                if match.groups():
                                    name = match.group(1)
                                else:
                                    name = match.group(0)
                                
                                if name and len(name) > 1:
                                    functions.append({
                                        'name': name,
                                        'type': category.rstrip('s'),  # Remove plural
                                        'signature': match.group(0),
                                        'category': source_type,
                                        'line_number': 1
                                    })
                    else:
                        for match in re.finditer(pattern, content, re.IGNORECASE):
                            if match.groups():
                                name = match.group(1)
                            else:
                                name = match.group(0)
                            
                            if name and len(name) > 1:
                                functions.append({
                                    'name': name,
                                    'type': category.rstrip('s'),  # Remove plural
                                    'signature': match.group(0),
                                    'category': source_type,
                                    'line_number': content[:match.start()].count('\n') + 1
                                })
        
        # Remove duplicates
        seen = set()
        unique_functions = []
        for func in functions:
            key = (func['name'], func['type'], func['category'])
            if key not in seen:
                seen.add(key)
                unique_functions.append(func)
        
        return unique_functions[:20]  # Limit to prevent noise
    
    def enhance_chunk(self, chunk_file: Path) -> bool:
        """Enhance a chunk with better function extraction"""
        try:
            with open(chunk_file, 'r', encoding='utf-8') as f:
                chunk_data = json.load(f)
            
            # Skip if content is just metadata
            content = chunk_data.get('content', '')
            if content.startswith("{'url':") or content.startswith('{"url":'):
                return False
            
            # Extract enhanced functions
            source_type = chunk_data.get('source_type', '')
            enhanced_functions = self.extract_enhanced_functions(content, source_type)
            
            # Update chunk if we found functions
            if enhanced_functions and len(enhanced_functions) > len(chunk_data.get('functions', [])):
                chunk_data['functions'] = enhanced_functions
                chunk_data['metadata']['enhanced_functions'] = len(enhanced_functions)
                chunk_data['processing_timestamp'] = datetime.now().isoformat()
                
                # Save enhanced chunk
                with open(chunk_file, 'w', encoding='utf-8') as f:
                    json.dump(chunk_data, f, indent=2, ensure_ascii=False)
                
                return True
            
            return False
            
        except Exception as e:
            print(f"Error enhancing {chunk_file}: {e}")
            return False
    
    def validate_corpus(self) -> Dict[str, Any]:
        """Validate entire processed corpus"""
        print("Starting corpus validation...")
        
        # Find all chunk files
        chunk_files = list((self.processed_dir / "chunks").glob("*.json"))
        print(f"Found {len(chunk_files)} chunk files to validate")
        
        validation_stats = {
            'total_chunks': len(chunk_files),
            'valid_chunks': 0,
            'invalid_chunks': 0,
            'chunks_with_warnings': 0,
            'enhanced_chunks': 0,
            'total_errors': 0,
            'total_warnings': 0,
            'by_source_type': defaultdict(int),
            'by_content_type': defaultdict(int),
            'function_stats': defaultdict(int),
            'content_quality': {
                'metadata_only': 0,
                'short_content': 0,
                'has_code': 0,
                'has_functions': 0
            }
        }
        
        all_errors = []
        all_warnings = []
        enhanced_count = 0
        
        # Validate and enhance chunks
        for chunk_file in tqdm(chunk_files, desc="Validating chunks"):
            try:
                with open(chunk_file, 'r', encoding='utf-8') as f:
                    chunk_data = json.load(f)
                
                # Validate schema
                result = self.validate_chunk_schema(chunk_data, chunk_file)
                
                if result.is_valid:
                    validation_stats['valid_chunks'] += 1
                else:
                    validation_stats['invalid_chunks'] += 1
                    all_errors.extend(result.errors)
                
                if result.warnings:
                    validation_stats['chunks_with_warnings'] += 1
                    all_warnings.extend(result.warnings)
                
                validation_stats['total_errors'] += len(result.errors)
                validation_stats['total_warnings'] += len(result.warnings)
                
                # Update statistics
                source_type = chunk_data.get('source_type', 'unknown')
                content_type = chunk_data.get('content_type', 'unknown')
                validation_stats['by_source_type'][source_type] += 1
                validation_stats['by_content_type'][content_type] += 1
                
                # Content quality stats
                content = chunk_data.get('content', '')
                if content.startswith("{'url':") or content.startswith('{"url":'):
                    validation_stats['content_quality']['metadata_only'] += 1
                elif len(content.strip()) < 50:
                    validation_stats['content_quality']['short_content'] += 1
                
                if result.stats.get('has_code_blocks', False):
                    validation_stats['content_quality']['has_code'] += 1
                
                if result.stats.get('function_count', 0) > 0:
                    validation_stats['content_quality']['has_functions'] += 1
                    validation_stats['function_stats'][source_type] += result.stats['function_count']
                
                # Try to enhance chunk
                if self.enhance_chunk(chunk_file):
                    enhanced_count += 1
                
            except Exception as e:
                print(f"Error processing {chunk_file}: {e}")
                validation_stats['invalid_chunks'] += 1
        
        validation_stats['enhanced_chunks'] = enhanced_count
        
        # Save validation report
        report = {
            'validation_timestamp': datetime.now().isoformat(),
            'statistics': dict(validation_stats),
            'sample_errors': all_errors[:10],
            'sample_warnings': all_warnings[:10],
            'recommendations': self.generate_recommendations(validation_stats)
        }
        
        report_file = self.processed_dir / "validation_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\nValidation completed:")
        print(f"  Total chunks: {validation_stats['total_chunks']}")
        print(f"  Valid chunks: {validation_stats['valid_chunks']}")
        print(f"  Invalid chunks: {validation_stats['invalid_chunks']}")
        print(f"  Chunks with warnings: {validation_stats['chunks_with_warnings']}")
        print(f"  Enhanced chunks: {enhanced_count}")
        print(f"  Total errors: {validation_stats['total_errors']}")
        print(f"  Total warnings: {validation_stats['total_warnings']}")
        print(f"  By source type: {dict(validation_stats['by_source_type'])}")
        print(f"  Content quality: {dict(validation_stats['content_quality'])}")
        
        return dict(validation_stats)
    
    def generate_recommendations(self, stats: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on validation results"""
        recommendations = []
        
        if stats['content_quality']['metadata_only'] > stats['total_chunks'] * 0.1:
            recommendations.append("High number of metadata-only chunks detected. Consider filtering these out or improving content extraction.")
        
        if stats['content_quality']['has_functions'] < stats['total_chunks'] * 0.1:
            recommendations.append("Low function extraction rate. Consider improving function detection patterns.")
        
        if stats['invalid_chunks'] > 0:
            recommendations.append("Some chunks have schema validation errors. Review and fix these chunks.")
        
        if stats['content_quality']['short_content'] > stats['total_chunks'] * 0.2:
            recommendations.append("Many chunks have very short content. Consider adjusting chunking strategy.")
        
        return recommendations
    
    def create_enhanced_function_catalog(self):
        """Create an enhanced function catalog from all chunks"""
        print("Creating enhanced function catalog...")
        
        chunk_files = list((self.processed_dir / "chunks").glob("*.json"))
        all_functions = []
        
        for chunk_file in tqdm(chunk_files, desc="Extracting functions"):
            try:
                with open(chunk_file, 'r', encoding='utf-8') as f:
                    chunk_data = json.load(f)
                
                functions = chunk_data.get('functions', [])
                for func in functions:
                    func['source_chunk'] = chunk_data['chunk_id']
                    func['source_file'] = chunk_data['source_file']
                    all_functions.append(func)
                    
            except Exception as e:
                print(f"Error processing {chunk_file}: {e}")
        
        # Group functions by category and type
        catalog = {
            'functions': all_functions,
            'total_functions': len(all_functions),
            'by_category': defaultdict(list),
            'by_type': defaultdict(list),
            'created': datetime.now().isoformat()
        }
        
        for func in all_functions:
            catalog['by_category'][func.get('category', 'unknown')].append(func)
            catalog['by_type'][func.get('type', 'unknown')].append(func)
        
        # Convert defaultdicts to regular dicts
        catalog['by_category'] = dict(catalog['by_category'])
        catalog['by_type'] = dict(catalog['by_type'])
        
        # Save enhanced catalog
        catalog_file = self.processed_dir / "functions" / "enhanced_function_catalog.json"
        with open(catalog_file, 'w', encoding='utf-8') as f:
            json.dump(catalog, f, indent=2, ensure_ascii=False)
        
        print(f"Enhanced function catalog created with {len(all_functions)} functions")
        return catalog

def main():
    parser = argparse.ArgumentParser(description='Validate and enhance processed corpus')
    parser.add_argument('--processed-dir', default='data/processed', help='Processed data directory')
    
    args = parser.parse_args()
    
    validator = SchemaValidator(args.processed_dir)
    
    # Run validation and enhancement
    stats = validator.validate_corpus()
    
    # Create enhanced function catalog
    catalog = validator.create_enhanced_function_catalog()
    
    print(f"\nValidation and enhancement completed.")
    print(f"Enhanced function catalog: {catalog['total_functions']} functions")
    print(f"By category: {[(k, len(v)) for k, v in catalog['by_category'].items()]}")

if __name__ == "__main__":
    main()