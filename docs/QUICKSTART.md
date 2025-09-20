# MLSCP Quick Start Guide

Get MLSCP running in 5 minutes.

## Prerequisites

- Python 3.8+
- pip package manager

## Installation

### Option 1: Install from PyPI (Recommended)
```bash
pip install mlscp
```

### Option 2: Install from Source
```bash
git clone https://github.com/mlscp/mlscp.git
cd mlscp
pip install -e ".[dev]"
```

## Basic Usage

### 1. Initialize Vocabulary for Your Project

```bash
# Navigate to your project directory
cd /path/to/your/project

# Generate MLSCP vocabulary
mlscp vocab init . --extensions .py .js .ts
```

This creates a `.mlscp_vocab.json` file with abbreviated file paths:
```json
{
  "src/config.py": "s/co",
  "utils/file_manager.py": "u/fm",
  "tests/test_parser.py": "t/tp"
}
```

### 2. Parse MLSCP Commands

```python
from mlscp import parse

# Parse a file addition command
result = parse('F+ s/co > ln47 + "retry_logic()"')
print(result)
# Output: {
#   "operation": "F+",
#   "target": "s/co", 
#   "location": {"type": "line", "line": 47},
#   "action": {"content": "retry_logic()"}
# }
```

### 3. Use with Context

```python
# Command with context metadata
result = parse('F+ s/co > + "new_function()" CTX{"intent":"refactor","priority":"high"}')
print(result["context"])
# Output: {"intent": "refactor", "priority": "high"}
```

## Command Examples

### File Operations
```mlscp
F+ s/co > ln47 + "new_code()"          # Add code at line 47
F~ s/co > ln10-20 ~ "replacement"      # Modify lines 10-20
F- s/co > ln5                          # Delete line 5
F? s/co > ln1-50                       # Query lines 1-50
```

### Variable Operations
```mlscp
V+ db/cfg > + "localhost"              # Add variable
V~ db/cfg > ~ "prod-server"            # Modify variable
V? db/cfg                              # Query variable
```

### Module and Line Operations
```mlscp
M? s/co                                # Query module
L? s/co > ln42                         # Query specific line
```

### Complex Payloads
```mlscp
# Auto-encoded for special characters
F+ s/co > ln1 + "if x > 5: print('Hello > World')"

# With base64 encoding
F+ s/co > ln1 + base64:aWYgeCA+IDU6IHByaW50KCdIZWxsbyA+IFdvcmxkJyk=
```

## Python API

### Basic Parsing
```python
from mlscp import MLSCPParser

parser = MLSCPParser()
command = parser.parse('F+ s/co > + "code"')
```

### Vocabulary Management
```python
from mlscp import MLSCPVocabulary

vocab = MLSCPVocabulary("./my_project")
vocab.generate_vocabulary(['.py', '.js'])
vocab.save_vocabulary()

# Lookup abbreviations
abbr = vocab.vocabulary["src/config.py"]  # "s/co"
path = vocab.reverse_lookup["s/co"]       # "src/config.py"
```

### Error Handling
```python
from mlscp import InvalidSyntaxError, ValidationError

try:
    result = parser.parse("INVALID COMMAND")
except InvalidSyntaxError as e:
    print(f"Syntax error: {e.message}")
except ValidationError as e:
    print(f"Validation error: {e.message}")
```

## Testing Your Setup

Run the test suite to verify everything works:

```bash
# Basic test
python -c "from mlscp import parse; print('✓ MLSCP installed:', parse('F+ test > + \"ok\"')['operation'])"

# Full test suite
pytest tests/ -v

# Grammar validation tests
pytest tests/test_grammar_validation.py -v
```

## Next Steps

- Read the [Complete Documentation](README.md)
- Check the [ABNF Grammar](docs/mlscp_grammar.abnf)
- View [Example Scripts](examples/)
- Run [Benchmarks](benchmarks/)

## Common Issues

### Import Error
```
ModuleNotFoundError: No module named 'mlscp'
```
**Solution**: Ensure you're in the correct virtual environment and MLSCP is installed.

### Vocabulary File Not Found
```
FileNotFoundError: .mlscp_vocab.json not found
```
**Solution**: Run `mlscp vocab init .` in your project directory.

### Parsing Errors
```
InvalidSyntaxError: Unrecognized command
```
**Solution**: Check command syntax against the [grammar](docs/mlscp_grammar.abnf).

## Getting Help

- **Documentation**: See [docs/](docs/)
- **Examples**: See [examples/](examples/) 
- **Issues**: Report bugs on GitHub
- **Grammar Reference**: [docs/mlscp_grammar.abnf](docs/mlscp_grammar.abnf)

---

**Total setup time: ~5 minutes**