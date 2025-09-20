#!/usr/bin/env python3
"""
MLSCP Command Line Interface

Provides command-line tools for parsing, validating, and working with MLSCP commands.
"""

import json
import sys
from typing import Optional

import click

from ..core.grammar_parser import InvalidSyntaxError, ValidationError
from ..core.parser import MLSCPParser


@click.group()
@click.version_option(version="0.1.0", prog_name="mlscp")
def cli():
    """MLSCP - Micro LLM Swarm Communication Protocol

    A token-efficient, deterministic command language for agent-to-agent communication.
    """


@cli.command()
@click.argument("command", required=True)
@click.option("--json", "output_json", is_flag=True, help="Output results in JSON format")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output with timing information")
def parse(command: str, output_json: bool, verbose: bool):
    """Parse an MLSCP command and display the result.

    COMMAND: The MLSCP command string to parse

    Examples:
      mlscp parse 'F+ config.json > + "{\\"debug\\": true}"'
      mlscp parse 'V? user_settings > ?' --json
    """
    parser = MLSCPParser()

    try:
        import time
        start_time = time.time()
        result = parser.parse(command)
        parse_time = (time.time() - start_time) * 1000

        if output_json:
            output = {
                "command": command,
                "parsed": result,
                "success": True
            }
            if verbose:
                output["parse_time_ms"] = round(parse_time, 3)
            click.echo(json.dumps(output, indent=2))
        else:
            click.echo(f"✅ Successfully parsed: {command}")
            click.echo(f"   Operation: {result.get('operation', 'Unknown')}")
            click.echo(f"   Target: {result.get('target', 'Unknown')}")
            if result.get("location"):
                click.echo(f"   Location: {result['location']}")
            if result.get("action"):
                action = result["action"]
                click.echo(f"   Action: {action.get('operation', 'Unknown')}")
                if action.get("content"):
                    content = action["content"][:50] + "..." if len(action["content"]) > 50 else action["content"]
                    click.echo(f"   Content: {content}")
            if result.get("context"):
                click.echo(f"   Context: {result['context']}")
            if verbose:
                click.echo(f"   Parse Time: {parse_time:.3f}ms")

    except (InvalidSyntaxError, ValidationError) as e:
        if output_json:
            output = {
                "command": command,
                "error": str(e),
                "error_type": type(e).__name__,
                "success": False
            }
            click.echo(json.dumps(output, indent=2))
        else:
            click.echo(f"❌ Parse Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        if output_json:
            output = {
                "command": command,
                "error": f"Unexpected error: {e}",
                "error_type": "UnexpectedError",
                "success": False
            }
            click.echo(json.dumps(output, indent=2))
        else:
            click.echo(f"💥 Unexpected Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("commands", nargs=-1, required=True)
@click.option("--json", "output_json", is_flag=True, help="Output results in JSON format")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output with timing information")
def validate(commands, output_json: bool, verbose: bool):
    """Validate one or more MLSCP commands.

    COMMANDS: One or more MLSCP command strings to validate

    Examples:
      mlscp validate 'F+ test.txt > + "hello"' 'V? config > ?'
      mlscp validate 'F+ file.txt > + "content"' --json
    """
    parser = MLSCPParser()
    results = []
    success_count = 0

    for i, command in enumerate(commands, 1):
        try:
            import time
            start_time = time.time()
            result = parser.parse(command)
            parse_time = (time.time() - start_time) * 1000

            success_count += 1
            if output_json:
                results.append({
                    "command": command,
                    "valid": True,
                    "parsed": result,
                    "parse_time_ms": round(parse_time, 3) if verbose else None
                })
            else:
                click.echo(f"✅ Command {i}: Valid")
                if verbose:
                    click.echo(f"   Parse Time: {parse_time:.3f}ms")

        except (InvalidSyntaxError, ValidationError) as e:
            if output_json:
                results.append({
                    "command": command,
                    "valid": False,
                    "error": str(e),
                    "error_type": type(e).__name__
                })
            else:
                click.echo(f"❌ Command {i}: Invalid - {e}")
        except Exception as e:
            if output_json:
                results.append({
                    "command": command,
                    "valid": False,
                    "error": f"Unexpected error: {e}",
                    "error_type": "UnexpectedError"
                })
            else:
                click.echo(f"💥 Command {i}: Unexpected Error - {e}")

    if output_json:
        summary = {
            "total_commands": len(commands),
            "valid_commands": success_count,
            "success_rate": (success_count / len(commands)) * 100,
            "results": results
        }
        click.echo(json.dumps(summary, indent=2))
    else:
        click.echo("\n📊 Validation Summary:")
        click.echo(f"   Total Commands: {len(commands)}")
        click.echo(f"   Valid Commands: {success_count}")
        click.echo(f"   Success Rate: {(success_count / len(commands)) * 100:.1f}%")

    if success_count < len(commands):
        sys.exit(1)


@cli.command()
@click.option("--path", default=".", help="Project path to analyze (default: current directory)")
@click.option("--extensions", default=".py,.js,.ts", help="File extensions to include (comma-separated)")
@click.option("--output", "-o", help="Output file for vocabulary (default: stdout)")
def vocab(path: str, extensions: str, output: Optional[str]):
    """Generate MLSCP vocabulary for a project.

    This command analyzes a project directory and generates human-readable
    abbreviations for file paths that can be used in MLSCP commands.

    Examples:
      mlscp vocab --path ./my-project --extensions .py,.js
      mlscp vocab --output vocab.json
    """
    from ..core.vocabulary import MLSCPVocabulary
    
    # Parse extensions
    ext_list = [ext.strip() for ext in extensions.split(',')]
    
    # Create vocabulary generator
    vocab_generator = MLSCPVocabulary(path)
    
    click.echo(f"� Scanning {path} for files with extensions: {ext_list}")
    
    # Generate vocabulary
    new_vocab = vocab_generator.generate_vocabulary(ext_list)
    vocab_generator.save_vocabulary()
    
    # Get statistics
    stats = vocab_generator.stats()
    
    click.echo(f"✅ Generated {stats['total_files']} abbreviations")
    click.echo(f"📊 Compression: {stats['avg_compression']}%")
    click.echo(f"🔄 Collision rate: {stats['collision_rate']}%")
    click.echo(f"💾 Saved to {vocab_generator.vocab_file}")
    
    # Output results
    vocabulary = vocab_generator.list_vocabulary()
    
    if output:
        vocab_data = {
            "version": "1.0",
            "generated_by": "MLSCP CLI",
            "statistics": stats,
            "paths": vocabulary
        }
        with open(output, 'w') as f:
            json.dump(vocab_data, f, indent=2)
        click.echo(f"✅ Vocabulary also saved to {output}")
    else:
        click.echo("\n📝 Generated vocabulary:")
        for path, abbrev in sorted(vocabulary.items())[:10]:  # Show first 10
            click.echo(f"   {abbrev:15} → {path}")
        
        if len(vocabulary) > 10:
            click.echo(f"   ... and {len(vocabulary) - 10} more entries")
            click.echo(f"\n💡 Use --output <file> to save full vocabulary")


@cli.command()
@click.argument("file", type=click.File("r"))
@click.option("--json", "output_json", is_flag=True, help="Output results in JSON format")
def batch(file, output_json: bool):
    """Parse MLSCP commands from a file (one command per line).

    FILE: Input file containing MLSCP commands (use '-' for stdin)

    Examples:
      mlscp batch commands.txt
      echo 'F+ test.txt > + "hello"' | mlscp batch -
    """
    parser = MLSCPParser()
    results = []
    success_count = 0
    line_number = 0
    total_commands = 0

    for line in file:
        line_number += 1
        command = line.strip()

        if not command or command.startswith("#"):
            continue  # Skip empty lines and comments

        # Count every non-empty, non-comment command we attempt to process
        total_commands += 1

        try:
            result = parser.parse(command)
            success_count += 1

            if output_json:
                results.append({
                    "line": line_number,
                    "command": command,
                    "valid": True,
                    "parsed": result
                })
            else:
                click.echo(f"✅ Line {line_number}: {command}")

        except (InvalidSyntaxError, ValidationError) as e:
            if output_json:
                results.append({
                    "line": line_number,
                    "command": command,
                    "valid": False,
                    "error": str(e),
                    "error_type": type(e).__name__
                })
            else:
                click.echo(f"❌ Line {line_number}: {command}")
                click.echo(f"   Error: {e}")

    # Build summary using the total_commands counter (covers both JSON and non-JSON modes)
    if output_json:
        summary = {
            "total_commands": total_commands,
            "valid_commands": success_count,
            "success_rate": (success_count / total_commands) * 100 if total_commands else 0,
            "results": results
        }
        click.echo(json.dumps(summary, indent=2))
    else:
        if total_commands:
            click.echo("\n📊 Batch Processing Summary:")
            click.echo(f"   Total Commands: {total_commands}")
            click.echo(f"   Valid Commands: {success_count}")
            click.echo(f"   Success Rate: {(success_count / total_commands) * 100:.1f}%")
        else:
            click.echo("📝 No commands found in input file")

    # If not all commands were valid, exit with non-zero status
    if success_count < total_commands:
        sys.exit(1)


if __name__ == "__main__":
    cli()
