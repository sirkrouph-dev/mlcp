#!/usr/bin/env bash
# MLSCP CLI helper for OpenClaw agents
# https://github.com/sirkrouph-dev/mlcp

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"
VOCAB_FILE="${MLSCP_VOCAB:-.mlscp_vocab.json}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if Python is available
check_python() {
    if command -v python3 &> /dev/null; then
        echo "python3"
    elif command -v python &> /dev/null; then
        echo "python"
    else
        echo ""
    fi
}

PYTHON=$(check_python)

# Parse command using Python mlscp library
parse_command() {
    local cmd="$1"
    
    if [[ -z "$PYTHON" ]]; then
        echo -e "${RED}Error: Python not found. Install Python 3.8+ for full functionality.${NC}"
        exit 1
    fi
    
    $PYTHON -c "
import sys
import json
try:
    from mlscp import parse
    cmd = parse('''$cmd''')
    result = {
        'operation': cmd.operation.name if hasattr(cmd.operation, 'name') else str(cmd.operation),
        'target': cmd.target,
        'location': str(cmd.location) if cmd.location else None,
        'action': {
            'type': cmd.action.action_type.value if cmd.action else None,
            'content': cmd.action.content if cmd.action else None
        } if cmd.action else None,
        'context': cmd.context
    }
    print(json.dumps(result, indent=2))
except ImportError:
    print(json.dumps({'error': 'mlscp package not installed. Run: pip install mlscp'}))
    sys.exit(1)
except Exception as e:
    print(json.dumps({'error': str(e)}))
    sys.exit(1)
"
}

# Validate command syntax
validate_command() {
    local cmd="$1"
    
    if [[ -z "$PYTHON" ]]; then
        echo -e "${RED}Error: Python not found.${NC}"
        exit 1
    fi
    
    $PYTHON -c "
import sys
try:
    from mlscp import parse
    cmd = parse('''$cmd''')
    print('✓ Valid MLSCP command')
    print(f'  Operation: {cmd.operation.name if hasattr(cmd.operation, \"name\") else cmd.operation}')
    print(f'  Target: {cmd.target}')
    if cmd.location:
        print(f'  Location: {cmd.location}')
    if cmd.action:
        print(f'  Action: {cmd.action.action_type.value} -> {cmd.action.content[:50] if cmd.action.content else \"(none)\"}...')
    sys.exit(0)
except ImportError:
    print('✗ Error: mlscp package not installed')
    print('  Run: pip install mlscp')
    sys.exit(1)
except Exception as e:
    print(f'✗ Invalid: {e}')
    sys.exit(1)
"
}

# Initialize vocabulary for a project
vocab_init() {
    local project_path="${1:-.}"
    local extensions="${2:-.py .js .ts .go .rs .java}"
    
    if [[ -z "$PYTHON" ]]; then
        echo -e "${RED}Error: Python not found.${NC}"
        exit 1
    fi
    
    echo -e "${BLUE}Generating vocabulary for: $project_path${NC}"
    
    $PYTHON -c "
import sys
import json
from pathlib import Path

try:
    from mlscp.core.vocabulary import VocabularyGenerator
    
    gen = VocabularyGenerator('$project_path')
    extensions = '$extensions'.split()
    gen.generate_vocabulary(extensions)
    gen.save_vocabulary()
    
    vocab = gen.vocabulary
    print(f'✓ Created .mlscp_vocab.json with {len(vocab)} file mappings')
    print('Sample mappings:')
    for abbrev, path in list(vocab.items())[:5]:
        print(f'  {abbrev} → {path}')
    if len(vocab) > 5:
        print(f'  ... and {len(vocab) - 5} more')
except ImportError:
    print('Error: mlscp package not installed. Run: pip install mlscp')
    sys.exit(1)
except Exception as e:
    print(f'Error: {e}')
    sys.exit(1)
"
}

# List vocabulary mappings
vocab_list() {
    if [[ ! -f "$VOCAB_FILE" ]]; then
        echo -e "${YELLOW}No vocabulary file found. Run: mlscp.sh vocab init${NC}"
        exit 1
    fi
    
    if command -v jq &> /dev/null; then
        jq -r 'to_entries | .[] | "\(.key) → \(.value)"' "$VOCAB_FILE"
    else
        cat "$VOCAB_FILE"
    fi
}

# Compress natural language to MLSCP (requires LLM - placeholder)
compress_command() {
    local text="$1"
    echo -e "${YELLOW}Note: Compression requires LLM integration.${NC}"
    echo "Input: $text"
    echo ""
    echo "Manual compression guide:"
    echo "  1. Identify operation: add(+), modify(~), delete(-), query(?)"
    echo "  2. Identify target type: F(ile), V(ariable), L(og), M(odule)"
    echo "  3. Use vocabulary abbreviation for file path"
    echo "  4. Add location specifier: ln47, fn:name, cls:Name"
    echo "  5. Add content in quotes"
    echo ""
    echo "Example:"
    echo "  Input:  'Add error handling to main function in app.py'"
    echo "  Output: F+ s/app > fn:main + 'error handling'"
}

# Show help
show_help() {
    echo "MLSCP CLI - Micro LLM Swarm Communication Protocol"
    echo ""
    echo "Usage: mlscp.sh <command> [arguments]"
    echo ""
    echo "Commands:"
    echo "  parse <command>       Parse an MLSCP command and show structure"
    echo "  validate <command>    Check if command syntax is valid"
    echo "  vocab init [path]     Generate vocabulary for a project"
    echo "  vocab list            List current vocabulary mappings"
    echo "  compress <text>       Convert natural language to MLSCP (guide)"
    echo "  help                  Show this help message"
    echo ""
    echo "Examples:"
    echo "  mlscp.sh parse \"F+ s/app > ln47 + 'code'\""
    echo "  mlscp.sh validate \"F~ u/fm > fn:process ~ 'new impl'\""
    echo "  mlscp.sh vocab init /path/to/project"
    echo ""
    echo "Documentation: https://github.com/sirkrouph-dev/mlcp"
}

# Main command router
case "${1:-help}" in
    parse)
        shift
        parse_command "$*"
        ;;
    validate)
        shift
        validate_command "$*"
        ;;
    vocab)
        case "${2:-}" in
            init)
                vocab_init "${3:-.}" "${4:-}"
                ;;
            list)
                vocab_list
                ;;
            *)
                echo "Usage: mlscp.sh vocab <init|list> [path]"
                exit 1
                ;;
        esac
        ;;
    compress)
        shift
        compress_command "$*"
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo -e "${RED}Unknown command: $1${NC}"
        echo "Run 'mlscp.sh help' for usage"
        exit 1
        ;;
esac
