#!/usr/bin/env python3
"""
Compile All Code Files Script

Aggregates all relevant source code files from the MLSCP project
into a single file for LLM analysis. Excludes bloat, dependencies,
and non-essential files.
"""

import os
from pathlib import Path

def should_include_file(file_path: Path) -> bool:
    """Determine if a file should be included in the compilation."""
    # Include these extensions
    include_extensions = {'.py', '.md', '.json', '.txt', '.yaml', '.yml', '.toml'}
    
    # Exclude these directories
    exclude_dirs = {
        '.venv', 'venv', '__pycache__', '.git', '.pytest_cache', 
        'node_modules', '.mypy_cache', 'dist', 'build', '.tox',
        '.coverage', 'htmlcov', '.env'
    }
    
    # Exclude these specific files
    exclude_files = {
        '.gitignore', '.env', '.coverage', 'poetry.lock', 'package-lock.json',
        'requirements-dev.txt', 'tox.ini', '.pre-commit-config.yaml',
        'Pipfile.lock', '.DS_Store', 'Thumbs.db'
    }
    
    # Check if any parent directory is in exclude list
    for part in file_path.parts:
        if part in exclude_dirs:
            return False
    
    # Check file extension
    if file_path.suffix not in include_extensions:
        return False
    
    # Check specific filename
    if file_path.name in exclude_files:
        return False
    
    # Exclude any generated results files
    if 'results' in file_path.name and file_path.suffix == '.json':
        return False
    
    return True

def compile_code_files(project_root: str, output_file: str):
    """Compile all relevant code files into a single file."""
    project_path = Path(project_root)
    
    with open(output_file, 'w', encoding='utf-8') as out_file:
        # Header
        out_file.write("# MLSCP Protocol - Complete Codebase\n")
        out_file.write("# Generated for LLM Analysis\n")
        out_file.write(f"# Project Root: {project_path.absolute()}\n")
        out_file.write("# " + "="*70 + "\n\n")
        
        # Collect all files
        all_files = []
        for root, dirs, files in os.walk(project_path):
            # Remove excluded directories from dirs list to prevent walking into them
            dirs[:] = [d for d in dirs if d not in {
                '.venv', 'venv', '__pycache__', '.git', '.pytest_cache', 
                'node_modules', '.mypy_cache', 'dist', 'build', '.tox'
            }]
            
            for file in files:
                file_path = Path(root) / file
                if should_include_file(file_path):
                    # Get relative path from project root
                    rel_path = file_path.relative_to(project_path)
                    all_files.append((rel_path, file_path))
        
        # Sort files for consistent output
        all_files.sort(key=lambda x: str(x[0]))
        
        # Write table of contents
        out_file.write("## TABLE OF CONTENTS\n")
        out_file.write("=" * 50 + "\n")
        for i, (rel_path, _) in enumerate(all_files, 1):
            out_file.write(f"{i:3d}. {rel_path}\n")
        out_file.write("\n" + "="*70 + "\n\n")
        
        # Write each file
        for i, (rel_path, full_path) in enumerate(all_files, 1):
            out_file.write(f"## FILE {i}: {rel_path}\n")
            out_file.write("=" * 70 + "\n")
            
            try:
                with open(full_path, 'r', encoding='utf-8') as in_file:
                    content = in_file.read()
                    
                # Add file info
                out_file.write(f"# Path: {rel_path}\n")
                out_file.write(f"# Size: {len(content)} characters\n")
                out_file.write(f"# Lines: {content.count(chr(10)) + 1}\n")
                out_file.write("# " + "-"*66 + "\n\n")
                
                # Write content
                out_file.write(content)
                
                # Ensure file ends with newline
                if not content.endswith('\n'):
                    out_file.write('\n')
                    
            except Exception as e:
                out_file.write(f"# ERROR: Could not read file - {e}\n")
            
            out_file.write("\n" + "="*70 + "\n\n")
        
        # Footer
        out_file.write("# END OF COMPILATION\n")
        out_file.write(f"# Total files processed: {len(all_files)}\n")

def main():
    """Main entry point."""
    project_root = "."
    output_file = "ALL_CODE_FILES.txt"
    
    print(f"🔄 Compiling all code files from {Path(project_root).absolute()}")
    print(f"📁 Output file: {output_file}")
    
    compile_code_files(project_root, output_file)
    
    # Get file size
    output_path = Path(output_file)
    if output_path.exists():
        size_kb = output_path.stat().st_size / 1024
        print(f"✅ Compilation complete!")
        print(f"📊 Output size: {size_kb:.1f} KB")
        print(f"📄 File: {output_path.absolute()}")
    else:
        print("❌ Compilation failed!")

if __name__ == "__main__":
    main()