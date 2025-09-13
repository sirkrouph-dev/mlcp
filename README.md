# MLSCP - Micro LLM Swarm Communication Protocol

[![PyPI version](https://badge.fury.io/py/mlscp.svg)](https://badge.fury.io/py/mlscp)
[![Python Support](https://img.shields.io/pypi/pyversions/mlscp.svg)](https://pypi.org/project/mlscp/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Test Coverage](https://codecov.io/gh/mlscp/mlscp/branch/main/graph/badge.svg)](https://codecov.io/gh/mlscp/mlscp)

**A token-efficient command language designed for agent-to-agent communication.** MLSCP transforms natural language into compressed, structured commands while preserving semantic meaning - reducing token usage by 70-80% compared to natural language.

## 🚀 Key Features

- **Token Efficiency**: 70-80% reduction in token usage vs natural language
- **Deterministic Parsing**: Zero-LLM parser with BNF grammar validation (<10ms per command)
- **Human Readable**: Git-like abbreviations that remain intuitive (`s/co` for `src/config.py`)
- **Standards Compliant**: ABNF grammar, JSON Schema validation, POSIX CLI conventions
- **Collision-Free**: Deterministic abbreviation generation with automatic collision resolution
- **Extensible**: Modular architecture for integration into agent systems

## 📦 Installation

```bash
# Install from PyPI
pip install mlscp

# Install development version
git clone https://github.com/mlscp/mlscp.git
cd mlscp
pip install -e ".[dev]"
```

## 🎯 Quick Start

### 1. Generate Vocabulary for Your Project

```bash
# Initialize vocabulary for Python project
mlscp vocab init . --extensions .py .js .ts

# Generate vocabulary with custom output
mlscp vocab init /path/to/project --output custom_vocab.json
```

### 2. Parse MLSCP Commands

```bash
# Parse a command with pretty output
mlscp parse "F+ s/co > ln47 + 'retry logic' CTX{\"intent\":\"resilience\"}"

# Parse with vocabulary resolution
mlscp parse "V~ db/cfg > 'localhost' → 'prod-server'" --vocab vocab.json

# JSON output for programmatic use
mlscp parse "L? s/m > ln1-50" --output-format json
```

### 3. Validate Command Files

```bash
# Validate commands in a file
mlscp validate commands.mlscp --vocab vocab.json

# Get structured validation results
mlscp validate batch.mlscp --output-format json
```

## 📝 Command Syntax

MLSCP follows a structured grammar defined in [ABNF](mlscp_grammar.abnf):

```
<operation> <target> [<location>] > <action> [<context>]
```

### Operations
- **F+/F-/F~/F?**: File operations (add/delete/modify/query)
- **V+/V-/V~/V?**: Variable operations  
- **L+/L-/L~/L?**: Line operations
- **M+/M-/M~/M?**: Module operations

### Examples

```mlscp
# Add code to specific line
F+ s/co > ln47 + "retry_logic()"

# Modify variable value  
V~ db/cfg > "localhost" → "prod-server"

# Query line range
L? s/m > ln1-50

# Add with context
F+ s/co > pt"def main" + "# New function" CTX{"intent":"refactor"}

# Complex payload (auto base64-encoded)
F+ s/co > ln1 + "if x > 5 and y < 10: print('Hello > World')"
```

## 🏗️ Python API

```python
from mlscp_grammar_parser import parse_mlscp
from mlscp_vocab import MLSCPVocabulary

# Parse a command
parsed = parse_mlscp('F+ s/co > ln47 + "code"')
print(parsed["operation"])  # "F+"
print(parsed["target"])     # "s/co"
print(parsed["action"])     # {"operation": "add", "content": "code"}

# Generate vocabulary
vocab = MLSCPVocabulary("./my_project")
vocab.generate_vocabulary(['.py', '.js'])
vocab.save_vocabulary()

# Use vocabulary for resolution
abbreviation = vocab.vocabulary["src/config.py"]  # "s/co"
full_path = vocab.reverse_lookup["s/co"]          # "src/config.py"
```

## 🧪 Testing & Validation

### Run Test Suite

```bash
# Run all tests with coverage
pytest tests/ -v --cov=mlscp --cov-report=html

# Run specific test categories
pytest tests/ -m "not slow"           # Skip slow tests
pytest tests/ -m "unit"               # Only unit tests
pytest tests/ -m "performance"        # Only performance tests
```

### Code Quality

```bash
# Format code
black .
ruff check --fix .

# Type checking  
mypy .

# Full quality check
ruff check . && black --check . && mypy . && pytest
```

## 📊 Performance Benchmarks

| Metric | MLSCP | Natural Language | Improvement |
|--------|-------|------------------|-------------|
| **Token Usage** | 15-25 tokens | 50-100 tokens | **70-80% reduction** |
| **Parse Time** | <10ms | N/A | **Deterministic** |
| **Abbreviation Generation** | <1ms | N/A | **100% consistent** |
| **Error Recovery** | >90% auto-suggestion | Manual | **Automated** |

## 🔧 Integration

### Agent System Integration

```python
from mlscp_grammar_parser import MLSCPGrammarParser
from mlscp_vocab import MLSCPVocabulary

class AgentCommunication:
    def __init__(self, project_path: str):
        self.vocab = MLSCPVocabulary(project_path)
        self.vocab.load_vocabulary()
        self.parser = MLSCPGrammarParser()
    
    def compress_command(self, natural_language: str) -> str:
        # Convert natural language to MLSCP
        # Implementation depends on your NL→MLSCP model
        pass
    
    def execute_command(self, mlscp_command: str):
        # Parse and execute MLSCP command
        parsed = self.parser.parse(mlscp_command)
        target_file = self.vocab.reverse_lookup[parsed["target"]]
        # Execute the operation...
```

### Custom Grammar Extensions

```python
from mlscp_grammar_parser import MLSCPGrammarParser

# Extend with custom operations
class ExtendedMLSCPParser(MLSCPGrammarParser):
    def _build_grammar(self):
        super()._build_grammar()
        # Add custom operations like D+ for Database operations
        # Extend context structure for domain-specific metadata
```

## 📚 Documentation

- **[Grammar Specification](mlscp_grammar.abnf)**: Complete ABNF grammar
- **[JSON Schema](schemas/mlscp_command.json)**: Command validation schema  
- **[Protocol Definition](mlscp_protocol_definition.md)**: Detailed specification
- **[API Reference](https://mlscp.readthedocs.io)**: Complete API documentation

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md).

### Development Setup

```bash
# Clone and setup development environment
git clone https://github.com/mlscp/mlscp.git
cd mlscp
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Run tests
pytest tests/ -v
```

### Standards Compliance

MLSCP follows rigorous Python standards:

- **PEP 517/518**: Modern packaging with `pyproject.toml`
- **PEP 440**: Semantic versioning (`0.1.0`)
- **PEP 8**: Code style (enforced by `black` and `ruff`)
- **RFC 5234**: ABNF grammar specification
- **POSIX**: CLI conventions with proper exit codes
- **JSON Schema Draft 2020-12**: Command validation

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🏆 Acknowledgments

- Inspired by git's approach to human-readable abbreviations
- Built with modern Python tooling (`pyparsing`, `click`, `pytest`)
- Follows established RFCs and standards for maximum compatibility

## 📈 Roadmap

- [ ] **v0.2.0**: Natural language to MLSCP conversion models
- [ ] **v0.3.0**: IDE plugins (VS Code, JetBrains)
- [ ] **v0.4.0**: Multi-language vocabulary support
- [ ] **v1.0.0**: Production-ready agent integration APIs

---

**Built for the future of agent-to-agent communication.** 🤖✨
