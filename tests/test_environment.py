#!/usr/bin/env python3
"""
Test script to verify the MLSCP CLI and environment setup.
"""

import subprocess
import sys
from pathlib import Path


def run_command(cmd, _description):
    """Run a command and return the result."""

    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=Path(__file__).parent)
        if result.stdout:
            pass
        if result.stderr:
            pass
        return result.returncode == 0
    except Exception:
        return False

def main():
    """Run all CLI tests."""

    # Use absolute path for venv python
    venv_python = str(Path(__file__).parent / ".venv" / "Scripts" / "python.exe")

    tests = [
        (f'"{venv_python}" --version', "Python version in venv"),
        (f'"{venv_python}" -c "import mlscp_parser; print(\'Parser import: OK\')"', "Parser import test"),
        (f'"{venv_python}" -c "from mlscp_cli import cli; print(\'CLI import: OK\')"', "CLI import test"),
        (f'"{venv_python}" -m mlscp_cli --version', "CLI version command"),
        (f'"{venv_python}" -m mlscp_cli --help', "CLI help command"),
        (f'"{venv_python}" -m pytest tests/ -q', "Test suite in venv"),
    ]

    results = []
    for cmd, desc in tests:
        success = run_command(cmd, desc)
        results.append((desc, success))


    passed = 0
    for _desc, success in results:
        if success:
            passed += 1


    if passed == len(results):
        return 0
    return 1

if __name__ == "__main__":
    sys.exit(main())
