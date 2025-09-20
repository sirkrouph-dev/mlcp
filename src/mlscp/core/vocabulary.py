#!/usr/bin/env python3
# MIT License - Copyright (c) 2025 sirkrouph-dev
# SPDX-License-Identifier: MIT

"""
MLSCP Vocabulary Generator

Generates deterministic abbreviations for file paths to use in MLSCP commands.
Provides git-like stable abbreviations with collision handling.

This module implements the Vocabulary Layer of MLSCP, converting file paths to
compressed, human-readable abbreviations while maintaining deterministic behavior
and collision resolution.

Key Features:
- Deterministic abbreviation generation (same input → same output)
- Collision handling with automatic numbering
- Git-like stable abbreviations
- Project-wide consistency with .mlscp_vocab.json
- Support for nested directory structures
- Configurable file extensions filtering

Example Usage:
    vocab = MLSCPVocabulary("/path/to/project")
    vocab.generate_vocabulary(['.py', '.js', '.ts'])
    abbrev = vocab.get_abbreviation("src/components/UserProfile.py")  # → "sc/up"
    vocab.save_vocabulary()
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any
from collections import defaultdict
import argparse


class MLSCPVocabulary:
    """
    MLSCP Vocabulary Generator
    
    Generates deterministic, collision-free abbreviations for file paths.
    Maintains project-wide consistency and provides git-like stable identifiers.
    """
    
    def __init__(self, project_path: str):
        """
        Initialize vocabulary generator for a project.
        
        Args:
            project_path: Root path of the project to generate vocabulary for
        """
        self.project_path = Path(project_path).resolve()
        self.vocab_file = self.project_path / ".mlscp_vocab.json"
        self.vocabulary: Dict[str, str] = {}
        self.reverse_lookup: Dict[str, str] = {}
        self.collision_counter: Dict[str, int] = defaultdict(int)
        
        # Load existing vocabulary if available
        self.load_vocabulary()
    
    def load_vocabulary(self) -> None:
        """Load existing vocabulary from .mlscp_vocab.json if it exists."""
        if self.vocab_file.exists():
            try:
                with open(self.vocab_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.vocabulary = data.get('paths', {})
                    self.reverse_lookup = {v: k for k, v in self.vocabulary.items()}
                    
                    # Rebuild collision counter from existing abbreviations
                    for abbrev in self.vocabulary.values():
                        base = re.sub(r'\d+$', '', abbrev)
                        if base != abbrev:
                            # Extract number from abbreviation like "sc/up1" → 1
                            match = re.search(r'(\d+)$', abbrev)
                            if match:
                                num = int(match.group(1))
                                self.collision_counter[base] = max(self.collision_counter[base], num)
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Warning: Could not load existing vocabulary: {e}")
                self.vocabulary = {}
                self.reverse_lookup = {}
    
    def save_vocabulary(self) -> None:
        """Save vocabulary to .mlscp_vocab.json."""
        vocab_data = {
            "version": "1.0",
            "generated_by": "MLSCP Vocabulary Generator",
            "project_path": str(self.project_path),
            "total_paths": len(self.vocabulary),
            "paths": self.vocabulary
        }
        
        with open(self.vocab_file, 'w', encoding='utf-8') as f:
            json.dump(vocab_data, f, indent=2, sort_keys=True)
    
    def _generate_path_abbreviation(self, file_path: str) -> str:
        """
        Generate abbreviation for a single file path.
        
        Args:
            file_path: Relative file path from project root
            
        Returns:
            Abbreviated path string
        """
        # Normalize path separators
        normalized_path = file_path.replace('\\', '/')
        
        # Split into parts
        parts = normalized_path.split('/')
        
        # Handle different cases
        if len(parts) == 1:
            # Single file in root: "main.py" → "m"
            return self._abbreviate_filename(parts[0])
        
        # Multiple parts: abbreviate each directory and file
        abbreviated_parts = []
        
        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                # Last part is filename
                abbreviated_parts.append(self._abbreviate_filename(part))
            else:
                # Directory part
                abbreviated_parts.append(self._abbreviate_directory(part))
        
        return '/'.join(abbreviated_parts)
    
    def _abbreviate_directory(self, directory: str) -> str:
        """
        Abbreviate a directory name.
        
        Examples:
        - "src" → "s"
        - "components" → "c"
        - "user_profile" → "up"
        - "chain_orchestrator" → "co"
        """
        # Remove common prefixes/suffixes
        clean_dir = directory.lower()
        
        # Handle special cases
        if clean_dir in ['src', 'lib', 'bin', 'doc', 'docs', 'test', 'tests']:
            return clean_dir[0]
        
        # Handle underscore/dash separated words
        if '_' in clean_dir or '-' in clean_dir:
            words = re.split(r'[_-]', clean_dir)
            if len(words) > 1:
                return ''.join(word[0] for word in words if word)
        
        # Handle camelCase
        camel_matches = re.findall(r'[A-Z][a-z]*|^[a-z]+', directory)
        if len(camel_matches) > 1:
            return ''.join(word[0].lower() for word in camel_matches)
        
        # Default: first letter
        return clean_dir[0] if clean_dir else 'd'
    
    def _abbreviate_filename(self, filename: str) -> str:
        """
        Abbreviate a filename (including extension).
        
        Examples:
        - "UserProfile.py" → "up"
        - "chain_orchestrator.py" → "co"
        - "main.js" → "m"
        """
        # Remove extension for abbreviation
        name, ext = os.path.splitext(filename)
        
        # Handle underscore/dash separated words
        if '_' in name or '-' in name:
            words = re.split(r'[_-]', name.lower())
            if len(words) > 1:
                return ''.join(word[0] for word in words if word)
        
        # Handle camelCase
        camel_matches = re.findall(r'[A-Z][a-z]*|^[a-z]+', name)
        if len(camel_matches) > 1:
            return ''.join(word[0].lower() for word in camel_matches)
        
        # Default: first letter of filename
        return name.lower()[0] if name else 'f'
    
    def _resolve_collision(self, abbreviation: str, file_path: str) -> str:
        """
        Resolve abbreviation collision by adding a number suffix.
        
        Args:
            abbreviation: The base abbreviation that collides
            file_path: The file path being abbreviated
            
        Returns:
            Non-colliding abbreviation with number suffix
        """
        if abbreviation not in self.reverse_lookup:
            return abbreviation
        
        # Check if this is the same file (no collision)
        if self.reverse_lookup[abbreviation] == file_path:
            return abbreviation
        
        # Find next available number
        base_abbrev = abbreviation
        counter = self.collision_counter[base_abbrev] + 1
        
        while f"{base_abbrev}{counter}" in self.reverse_lookup:
            counter += 1
        
        new_abbrev = f"{base_abbrev}{counter}"
        self.collision_counter[base_abbrev] = counter
        
        return new_abbrev
    
    def generate_vocabulary(self, extensions: List[str]) -> Dict[str, str]:
        """
        Generate vocabulary for all files with specified extensions.
        
        Args:
            extensions: List of file extensions to include (e.g., ['.py', '.js'])
            
        Returns:
            Dictionary mapping file paths to abbreviations
        """
        # Find all matching files
        matching_files = []
        
        for root, dirs, files in os.walk(self.project_path):
            # Skip common directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
            
            for file in files:
                if any(file.endswith(ext) for ext in extensions):
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, self.project_path)
                    matching_files.append(rel_path)
        
        # Sort for deterministic ordering
        matching_files.sort()
        
        # Generate abbreviations
        new_vocabulary = {}
        
        for file_path in matching_files:
            # Skip if already in vocabulary (preserves existing abbreviations)
            if file_path in self.vocabulary:
                new_vocabulary[file_path] = self.vocabulary[file_path]
                continue
            
            # Generate new abbreviation
            abbreviation = self._generate_path_abbreviation(file_path)
            
            # Resolve any collisions
            final_abbreviation = self._resolve_collision(abbreviation, file_path)
            
            # Store the mapping
            new_vocabulary[file_path] = final_abbreviation
            self.reverse_lookup[final_abbreviation] = file_path
        
        # Update vocabulary
        self.vocabulary.update(new_vocabulary)
        
        return new_vocabulary
    
    def get_abbreviation(self, file_path: str) -> Optional[str]:
        """
        Get abbreviation for a file path.
        
        Args:
            file_path: File path (relative to project root)
            
        Returns:
            Abbreviation if exists, None otherwise
        """
        # Normalize path
        normalized = file_path.replace('\\', '/')
        return self.vocabulary.get(normalized)
    
    def get_file_path(self, abbreviation: str) -> Optional[str]:
        """
        Get file path for an abbreviation.
        
        Args:
            abbreviation: The abbreviation to look up
            
        Returns:
            File path if exists, None otherwise
        """
        return self.reverse_lookup.get(abbreviation)
    
    def list_vocabulary(self) -> Dict[str, str]:
        """Return the current vocabulary."""
        return self.vocabulary.copy()
    
    def get_suggestions(self, partial_abbrev: str, max_suggestions: int = 5) -> List[str]:
        """
        Get abbreviation suggestions for a partial abbreviation.
        
        Args:
            partial_abbrev: Partial abbreviation to match
            max_suggestions: Maximum number of suggestions to return
            
        Returns:
            List of matching abbreviations
        """
        suggestions = []
        for abbrev in self.reverse_lookup.keys():
            if abbrev.startswith(partial_abbrev):
                suggestions.append(abbrev)
                if len(suggestions) >= max_suggestions:
                    break
        
        return suggestions
    
    def stats(self) -> Dict[str, Any]:
        """
        Get vocabulary statistics.
        
        Returns:
            Dictionary with vocabulary statistics
        """
        if not self.vocabulary:
            return {"total_files": 0, "avg_compression": 0, "collision_rate": 0}
        
        total_original_chars = sum(len(path) for path in self.vocabulary.keys())
        total_abbreviated_chars = sum(len(abbrev) for abbrev in self.vocabulary.values())
        
        collisions = sum(1 for abbrev in self.vocabulary.values() if re.search(r'\d+$', abbrev))
        
        return {
            "total_files": len(self.vocabulary),
            "avg_compression": round((1 - total_abbreviated_chars / total_original_chars) * 100, 1),
            "collision_rate": round(collisions / len(self.vocabulary) * 100, 1),
            "total_original_chars": total_original_chars,
            "total_abbreviated_chars": total_abbreviated_chars
        }


def main():
    """Command-line interface for vocabulary generation."""
    parser = argparse.ArgumentParser(description="MLSCP Vocabulary Generator")
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Init command
    init_parser = subparsers.add_parser('init', help='Initialize vocabulary for a project')
    init_parser.add_argument('path', help='Project path')
    init_parser.add_argument('--extensions', default='.py,.js,.ts', 
                           help='File extensions to include (comma-separated)')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List current vocabulary')
    list_parser.add_argument('--path', default='.', help='Project path')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show vocabulary statistics')
    stats_parser.add_argument('--path', default='.', help='Project path')
    
    # Lookup command
    lookup_parser = subparsers.add_parser('lookup', help='Look up abbreviation or path')
    lookup_parser.add_argument('query', help='Abbreviation or file path to look up')
    lookup_parser.add_argument('--path', default='.', help='Project path')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == 'init':
        extensions = [ext.strip() for ext in args.extensions.split(',')]
        vocab = MLSCPVocabulary(args.path)
        
        print(f"Generating vocabulary for {args.path}")
        print(f"Extensions: {extensions}")
        
        new_vocab = vocab.generate_vocabulary(extensions)
        vocab.save_vocabulary()
        
        stats = vocab.stats()
        print(f"\n✅ Generated {stats['total_files']} abbreviations")
        print(f"📊 Compression: {stats['avg_compression']}%")
        print(f"🔄 Collision rate: {stats['collision_rate']}%")
        print(f"💾 Saved to {vocab.vocab_file}")
        
    elif args.command == 'list':
        vocab = MLSCPVocabulary(args.path)
        vocabulary = vocab.list_vocabulary()
        
        if not vocabulary:
            print("No vocabulary found. Run 'init' first.")
            return
        
        print(f"MLSCP Vocabulary ({len(vocabulary)} files):")
        print("=" * 50)
        for path, abbrev in sorted(vocabulary.items()):
            print(f"{abbrev:15} → {path}")
    
    elif args.command == 'stats':
        vocab = MLSCPVocabulary(args.path)
        stats = vocab.stats()
        
        print("MLSCP Vocabulary Statistics:")
        print("=" * 30)
        print(f"Total files: {stats['total_files']}")
        print(f"Compression: {stats['avg_compression']}%")
        print(f"Collision rate: {stats['collision_rate']}%")
        print(f"Original chars: {stats['total_original_chars']}")
        print(f"Abbreviated chars: {stats['total_abbreviated_chars']}")
    
    elif args.command == 'lookup':
        vocab = MLSCPVocabulary(args.path)
        query = args.query
        
        # Try as abbreviation first
        file_path = vocab.get_file_path(query)
        if file_path:
            print(f"Abbreviation '{query}' → {file_path}")
            return
        
        # Try as file path
        abbreviation = vocab.get_abbreviation(query)
        if abbreviation:
            print(f"File path '{query}' → {abbreviation}")
            return
        
        # Try suggestions
        suggestions = vocab.get_suggestions(query)
        if suggestions:
            print(f"No exact match for '{query}'. Suggestions:")
            for suggestion in suggestions:
                path = vocab.get_file_path(suggestion)
                print(f"  {suggestion} → {path}")
        else:
            print(f"No match found for '{query}'")


if __name__ == "__main__":
    main()
