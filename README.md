# MLSCP - Micro LLM Swarm Communication Protocol

[![PyPI version](https://badge.fury.io/py/mlscp.svg)](https://badge.fury.io/py/mlscp)
[![Python Support](https://img.shields.io/pypi/pyversions/mlscp.svg)](https://pypi.org/project/mlscp/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**MLSCP is a token-efficient, deterministic command language for agent-to-agent communication in micro-LLM swarms.**

## 🚀 Quick Start

**Get running in 5 minutes:**

```bash
# Install
pip install mlscp

# Initialize vocabulary
mlscp vocab init . --extensions .py .js .ts

# Parse commands
python -c "from mlscp import parse; print(parse('F+ s/co > + \"code\"'))"
```

**→ [Complete Quick Start Guide](docs/QUICKSTART.md)**

## 🎯 Why MLSCP?

Modern LLM agent swarms need a protocol that:
- **Reduces communication overhead** (40-60% vs natural language, 50% vs JSON-RPC)
- **Eliminates ambiguity** (deterministic parsing, no LLM guesswork)
- **Enables routing** (specialist model selection)
- **Stays readable** (git-like abbreviations: `s/co` → `src/config.py`)

## 📦 Installation

```bash
# From PyPI (recommended)
pip install mlscp

# From source
git clone https://github.com/mlscp/mlscp.git
cd mlscp
pip install -e ".[dev]"
```

## 🎯 Command Examples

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
from mlscp import parse, MLSCPVocabulary

# Parse a command
parsed = parse('F+ s/co > ln47 + "code"')
print(parsed["operation"])  # "F+"
print(parsed["target"])     # "s/co"
print(parsed["action"])     # {"content": "code"}

# Generate vocabulary
vocab = MLSCPVocabulary("./my_project")
vocab.generate_vocabulary(['.py', '.js'])
vocab.save_vocabulary()

# Use vocabulary for resolution
abbreviation = vocab.vocabulary["src/config.py"]  # "s/co"
full_path = vocab.reverse_lookup["s/co"]          # "src/config.py"
```

## 🧪 Testing & Validation

```bash
# Run all tests with coverage
pytest tests/ -v --cov=mlscp --cov-report=html

# Run grammar validation tests
pytest tests/test_grammar_validation.py -v

# Quick verification
python -c "from mlscp import parse; print('✓ MLSCP works:', parse('F+ test > + \"ok\"')['operation'])"
```

**Grammar Compliance**: All parser output is validated against the [ABNF grammar](docs/mlscp_grammar.abnf) with 13 test categories covering operation types, target validation, payload formats, and error responses.

## 📊 Performance

| Metric | MLSCP | Natural Language | JSON-RPC | Improvement |
|--------|-------|------------------|----------|-------------|
| **Character Count** | 50-150 chars | 100-250 chars | 200-400 chars | **40-60% vs natural, 50% vs JSON-RPC** |
| **Parse Time** | <10ms | N/A | N/A | **Deterministic** |
| **Abbreviation Generation** | <1ms | N/A | N/A | **100% consistent** |
| **Error Recovery** | >90% auto-suggestion | Manual | Manual | **Automated** |
| **Agent Coordination** | Native context blocks | Verbose descriptions | Complex nested objects | **Structured metadata** |

## 📄 Documentation

- **[Quick Start](docs/QUICKSTART.md)** - 5-minute setup guide
- **[Documentation Index](docs/README.md)** - Complete documentation
- **[Protocol Definition](docs/protocol_definition.md)** - Full protocol specification
- **[ABNF Grammar](docs/mlscp_grammar.abnf)** - Formal grammar specification
- **[Examples](examples/)** - Usage examples and demos
- **[Benchmarks](benchmarks/)** - Performance tests

## 🏗️ Project Structure

```
mlscp/
├── docs/                    # Documentation
│   ├── QUICKSTART.md       # 5-minute setup guide
│   ├── README.md           # Documentation index
│   ├── protocol_definition.md
│   └── mlscp_grammar.abnf  # ABNF specification
├── src/mlscp/              # Core implementation
│   ├── core/               # Parser and grammar
│   ├── agents/             # Agent communication  
│   └── tools/              # Utilities
├── tests/                  # Test suite
│   └── test_grammar_validation.py  # Grammar compliance
├── examples/               # Usage examples
├── benchmarks/             # Performance tests
└── scripts/                # Development tools
```

## 🔧 Grammar Specification

MLSCP follows a structured grammar ([ABNF specification](docs/mlscp_grammar.abnf)):

```
<operation> <target> [<location>] > <action> [<context>]
```

**Operations**: `F+/F~/F-/F?` (files), `V+/V~/V?` (variables), `L?` (lines), `M?` (modules)  
**Targets**: Git-like abbreviations (`s/co` for `src/config.py`)  
**Actions**: `+` (add), `~` (modify), `-` (delete), `?` (query)  
**Context**: JSON metadata `CTX{"intent":"refactor"}`

## 🚦 Status

- ✅ **Core Parser**: Complete with ABNF compliance
- ✅ **Vocabulary System**: Deterministic abbreviation generation
- ✅ **Error Handling**: Standardized error codes and recovery
- ✅ **Test Suite**: 13 grammar validation test categories
- ✅ **Documentation**: Complete specification and guides
- 🔄 **Agent Integration**: Reference implementations available
- 🔄 **Performance Optimization**: Benchmarking and profiling

## 🤝 Contributing

1. Read the [Protocol Definition](docs/protocol_definition.md)
2. Check the [ABNF Grammar](docs/mlscp_grammar.abnf)  
3. Run tests: `pytest tests/ -v`
4. See [docs/](docs/) for development guidelines

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

**Token-efficient • Deterministic • Human-readable • Standards-compliant**