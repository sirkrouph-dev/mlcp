# MLSCP Skill for OpenClaw

[![GitHub](https://img.shields.io/badge/GitHub-sirkrouph--dev%2Fmlcp-blue)](https://github.com/sirkrouph-dev/mlcp)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A [ClawdHub](https://clawdhub.com) skill that enables [OpenClaw](https://openclaw.ai) agents to communicate using [MLSCP](https://github.com/sirkrouph-dev/mlcp) — the Micro LLM Swarm Communication Protocol.

## What is MLSCP?

MLSCP is a token-efficient command language designed for agent-to-agent communication. It compresses natural language instructions into structured commands that are:

- **70-80% smaller** than equivalent natural language
- **Deterministically parseable** by regex (no LLM needed)
- **Human-readable** with git-like path abbreviations
- **Self-documenting** with structured context blocks

## Why Use This Skill?

| Without MLSCP | With MLSCP |
|--------------|------------|
| "Please read the file located at src/utils/helper.py from line 10 to line 50" | `F? s/u/h > ln10-50` |
| ~95 tokens | ~15 tokens |
| Requires LLM to parse intent | Regex-parseable |
| Ambiguous | Precise |

**Save 70-80% on inter-agent communication costs.**

## Quick Demo

```bash
# Parse a command
./scripts/mlscp.sh parse "F+ s/app > ln47 + 'error handling'"

# Output:
{
  "operation": "FILE_ADD",
  "target": "s/app",
  "target_resolved": "src/app.py",
  "location": {"type": "line", "value": 47},
  "action": {"type": "add", "content": "error handling"}
}

# Validate syntax
./scripts/mlscp.sh validate "F~ u/fm > fn:process ~ 'optimized code'"
# ✓ Valid MLSCP command

# Generate vocabulary for a project
./scripts/mlscp.sh vocab init /path/to/project
# Created .mlscp_vocab.json with 47 file mappings
```

## Installation

### From ClawdHub
```bash
openclaw skills install mlscp
```

### From GitHub
```bash
openclaw skills add https://github.com/sirkrouph-dev/mlcp
```

### Manual
```bash
git clone https://github.com/sirkrouph-dev/mlcp.git ~/.openclaw/skills/mlscp
```

## Command Reference

### Operations

| Op | Name | Description | Example |
|----|------|-------------|---------|
| `F+` | File Add | Insert content at location | `F+ s/app > ln10 + 'code'` |
| `F~` | File Modify | Replace content at location | `F~ s/app > ln10-20 ~ 'new'` |
| `F-` | File Delete | Remove content at location | `F- s/app > ln10-15` |
| `F?` | File Query | Read content from location | `F? s/app > ln1-100` |
| `V+` | Var Add | Add variable | `V+ s/cfg + 'DEBUG=True'` |
| `V~` | Var Modify | Change variable value | `V~ s/cfg > 'DEBUG' ~ 'False'` |
| `V-` | Var Delete | Remove variable | `V- s/cfg > 'TEMP_VAR'` |
| `V?` | Var Query | Find variable | `V? s/cfg > 'API_*'` |
| `L+` | Log Add | Add log statement | `L+ s/app > fn:main + 'debug'` |
| `M+` | Module Add | Add import | `M+ s/app + 'import os'` |

### Locations

| Format | Meaning | Example |
|--------|---------|---------|
| `ln47` | Line 47 | `F? s/app > ln47` |
| `ln10-50` | Lines 10-50 | `F? s/app > ln10-50` |
| `fn:main` | Function named "main" | `F~ s/app > fn:main ~ 'code'` |
| `cls:User` | Class named "User" | `F? s/models > cls:User` |

### Context Blocks

Add metadata with CTX:
```
F+ s/app > ln47 + 'retry' CTX{"intent":"resilience","priority":"high"}
```

## Use Cases

### 1. Multi-Agent Coordination
Agents working on the same codebase can communicate changes efficiently:
```
Agent A → Agent B: F~ s/db > fn:connect ~ 'connection pooling'
Agent B → Agent A: F+ s/db > ln150 + 'pool cleanup' CTX{"depends_on":"connect"}
```

### 2. Code Review Bots
Compress review comments:
```
F~ s/auth > ln47-52 ~ 'use bcrypt' CTX{"severity":"security","confidence":0.95}
```

### 3. Automated Refactoring
Chain operations efficiently:
```
V- s/cfg > 'OLD_API_KEY'
V+ s/cfg + 'NEW_API_KEY=xyz'
M+ s/app + 'from new_sdk import client'
```

## Python API

```python
from mlscp import parse, MLSCPParser, VocabularyGenerator

# Quick parse
cmd = parse("F+ s/co > ln47 + 'code'")
print(cmd.operation)  # OperationType.FILE_ADD

# With vocabulary
vocab = VocabularyGenerator("/path/to/project")
vocab.generate_vocabulary([".py"])
parser = MLSCPParser(vocab.reverse_lookup)
cmd = parser.parse("F? s/app > ln1-100")

# Validation with suggestions
try:
    parser.parse("F+ typo > ln47")
except MLSCPParseError as e:
    print(e.suggestions)  # ["s/co", "s/cfg", "u/fm"]
```

## Performance

| Metric | Value |
|--------|-------|
| Token reduction | 70-80% |
| Parse time | <10ms |
| Vocabulary generation | <1s for 1000 files |
| Determinism | 100% |

## Contributing

See the main repository: https://github.com/sirkrouph-dev/mlcp

## License

MIT License - See [LICENSE](LICENSE)
