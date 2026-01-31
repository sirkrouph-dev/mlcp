# MLSCP Protocol Definition

## Overview

MLSCP (Micro LLM Swarm Communication Protocol) is a token-efficient command language for agent-to-agent communication. It reduces communication overhead by 70-80% compared to natural language while remaining human-readable and deterministically parseable.

## Design Principles

1. **Token Efficiency**: Minimize tokens while preserving semantic meaning
2. **Deterministic Parsing**: No LLM required to parse commands (regex-only)
3. **Human Readability**: Commands should be understandable at a glance
4. **Error Recovery**: Provide helpful suggestions on parse failures
5. **Extensibility**: Support new operations without breaking existing parsers

## Command Structure

```
<operation> <target> [> <location>] [<action> <content>] [CTX{<context>}]
```

### Components

| Component | Required | Description | Example |
|-----------|----------|-------------|---------|
| Operation | Yes | What to do | `F+`, `V~`, `M-` |
| Target | Yes | Where to do it | `s/co`, `u/fm` |
| Location | No | Specific position | `> ln47`, `> fn:main` |
| Action | No | Content operation | `+ 'code'`, `~ 'new'` |
| Context | No | Metadata | `CTX{"intent":"fix"}` |

## Operations

### Operation Codes

| Code | Target | Action | Meaning |
|------|--------|--------|---------|
| `F+` | File | Add | Insert content into file |
| `F~` | File | Modify | Replace content in file |
| `F-` | File | Delete | Remove content from file |
| `F?` | File | Query | Read content from file |
| `V+` | Variable | Add | Define new variable |
| `V~` | Variable | Modify | Change variable value |
| `V-` | Variable | Delete | Remove variable |
| `V?` | Variable | Query | Find variable(s) |
| `L+` | Log | Add | Insert logging statement |
| `L~` | Log | Modify | Update log level/message |
| `L-` | Log | Delete | Remove logging |
| `M+` | Module | Add | Add import statement |
| `M-` | Module | Delete | Remove import |
| `M?` | Module | Query | List imports |

## Vocabulary System

### Purpose

File paths are verbose. The vocabulary system creates deterministic, git-like abbreviations:

```
src/chain_orchestrator.py → s/co
utils/file_manager.py → u/fm
config/settings.py → c/s
```

### Rules

1. **Directory abbreviation**: First letter(s) of each directory
2. **File abbreviation**: First letter(s) of filename (without extension)
3. **Collision handling**: Append number suffix (`s/co1`, `s/co2`)
4. **Determinism**: Same input always produces same output

### Generation

```python
from mlscp import VocabularyGenerator

gen = VocabularyGenerator("/path/to/project")
gen.generate_vocabulary([".py", ".js"])
gen.save_vocabulary()  # Creates .mlscp_vocab.json
```

## Location Specifiers

| Format | Meaning | Example |
|--------|---------|---------|
| `ln<N>` | Line N | `ln47` |
| `ln<N>-<M>` | Lines N to M | `ln10-50` |
| `fn:<name>` | Function named | `fn:process_data` |
| `cls:<name>` | Class named | `cls:UserModel` |
| `fn:<cls>.<method>` | Method in class | `fn:User.validate` |

## Content Encoding

### Simple Content

Use quotes for simple content:
```
F+ s/app > ln47 + 'simple code here'
F~ u/fm > fn:main ~ "use double quotes too"
```

### Complex Content (Base64)

For content with special characters (`>`, `+`, `-`, `~`, `{`, `}`), use base64:
```
F+ s/app > ln47 + base64:aWYgeCA+IDUgYW5kIHkgPCAxMDo=
```

## Context Blocks

Structured metadata in JSON format:

```
CTX{"intent":"resilience","priority":"high","confidence":0.95}
```

### Standard Fields

| Field | Type | Description |
|-------|------|-------------|
| `intent` | string | What we're trying to achieve |
| `priority` | string | `low`, `medium`, `high`, `critical` |
| `confidence` | float | Agent's confidence (0.0-1.0) |
| `constraint` | string | Technical limitations |
| `depends_on` | string | Dependency reference |

## Error Handling

### Parse Errors

```python
try:
    cmd = parser.parse("F+ typo > ln47")
except MLSCPParseError as e:
    print(e.error_code)    # "TARGET_NOT_FOUND"
    print(e.suggestions)   # ["s/co", "s/cfg", "u/fm"]
    print(e.fix)          # "F+ s/co > ln47"
```

### Error Codes

| Code | Meaning | Recovery |
|------|---------|----------|
| `INVALID_OPERATION` | Unknown operation | Suggest valid operations |
| `TARGET_NOT_FOUND` | Unknown abbreviation | Suggest similar targets |
| `INVALID_LOCATION` | Malformed location | Show format examples |
| `SYNTAX_ERROR` | General parse failure | Show expected format |

## Performance

| Metric | Target | Actual |
|--------|--------|--------|
| Token reduction | >70% | 75-80% |
| Parse time | <10ms | ~5ms |
| Vocabulary generation | <1s | ~200ms/1000 files |
| Determinism | 100% | 100% |

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-01 | Initial release |

## See Also

- [Grammar Specification](grammar.abnf)
- [GitHub Repository](https://github.com/sirkrouph-dev/mlcp)
