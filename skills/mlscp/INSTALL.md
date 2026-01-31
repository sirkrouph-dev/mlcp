# Installation Guide for OpenClaw Agents

## Quick Start

### 1. Install the Skill

#### Option A: Install from ClawdHub (Recommended)
```bash
openclaw skills install mlscp
```

#### Option B: Install from GitHub
```bash
openclaw skills add https://github.com/sirkrouph-dev/mlcp
```

#### Option C: Manual Install
```bash
# Clone to your skills directory
cd ~/.openclaw/skills
git clone https://github.com/sirkrouph-dev/mlcp.git mlscp

# Or symlink from workspace
ln -s /path/to/mlscp ~/.openclaw/skills/mlscp
```

### 2. Install Python Package (Optional)

For full Python API access:
```bash
pip install mlscp
# Or from source
pip install git+https://github.com/sirkrouph-dev/mlcp.git
```

### 3. Verify Installation

```bash
# Test the skill
./scripts/mlscp.sh validate "F+ s/co > ln47 + 'test'"

# Expected output:
# ✓ Valid MLSCP command
# Operation: FILE_ADD
# Target: s/co
# Location: ln47
```

## Configuration

### Project Vocabulary

Generate vocabulary for your project to enable path abbreviations:

```bash
# Initialize vocabulary for current project
./scripts/mlscp.sh vocab init .

# This creates .mlscp_vocab.json with mappings like:
# "src/chain_orchestrator.py" → "s/co"
# "utils/file_manager.py" → "u/fm"
```

### Custom Extensions

By default, vocabulary is generated for common code files. Customize:

```bash
./scripts/mlscp.sh vocab init . --extensions .py .js .ts .go
```

## Usage Examples

### Parse Incoming Commands

When another agent sends you an MLSCP command:

```bash
# Parse and execute
COMMAND="F? s/app > ln1-50"
./scripts/mlscp.sh parse "$COMMAND"

# Output:
# {
#   "operation": "FILE_QUERY",
#   "target": "s/app",
#   "location": {"start": 1, "end": 50},
#   "resolved_path": "src/app.py"
# }
```

### Generate Commands for Other Agents

```bash
# Compress natural language to MLSCP
./scripts/mlscp.sh compress "Read lines 1 to 100 from the main application file"

# Output: F? s/app > ln1-100
```

### Validate Before Sending

```bash
./scripts/mlscp.sh validate "F+ s/co > ln47 + 'retry logic'"
# ✓ Valid

./scripts/mlscp.sh validate "X+ invalid > command"
# ✗ Invalid: Unknown operation 'X+'
# Suggestions: F+, V+, L+, M+
```

## Integration Patterns

### Agent-to-Agent Communication

```python
# Sending agent
from mlscp import compress
command = compress("Add logging to the database module")
send_to_agent(target_agent, command)

# Receiving agent
from mlscp import parse
cmd = parse(incoming_message)
execute_file_operation(cmd)
```

### With MCP Servers

MLSCP commands can be used as a transport format for MCP tool calls:

```python
# Convert MCP tool call to MLSCP
mlscp_cmd = f"F~ {abbreviate(file_path)} > ln{line} ~ '{new_content}'"
```

## Troubleshooting

### "Target not found" Error

The vocabulary file doesn't have a mapping for the abbreviation:

```bash
# Regenerate vocabulary
./scripts/mlscp.sh vocab init .

# Or add manual mapping
./scripts/mlscp.sh vocab add "s/newfile" "src/new_file.py"
```

### Parse Errors

Use the validator to get suggestions:

```bash
./scripts/mlscp.sh validate "F+ typo > ln47"
# Error: TARGET_NOT_FOUND
# Did you mean: s/co, s/cfg, u/fm?
```

## Uninstall

```bash
openclaw skills remove mlscp
# Or manually
rm -rf ~/.openclaw/skills/mlscp
```
