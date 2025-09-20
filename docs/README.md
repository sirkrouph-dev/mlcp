# MLSCP Documentation Index

Welcome to the MLSCP (Micro LLM Swarm Communication Protocol) documentation.

## Getting Started

- **[Quick Start Guide](QUICKSTART.md)** - Get running in 5 minutes
- **[Installation Guide](environment_setup.md)** - Detailed setup instructions

## Core Documentation

- **[Protocol Definition](protocol_definition.md)** - Complete protocol specification
- **[ABNF Grammar](mlscp_grammar.abnf)** - Formal grammar specification
- **[Grammar Reference](mlscp_grammar.txt)** - Human-readable grammar

## Development

- **[Adoption Roadmap](MLSCP_Adoption_Roadmap.md)** - Project roadmap and goals
- **[Linting & Code Quality](linting_fixes.md)** - Development standards

## API Reference

### Core Classes

- `MLSCPParser` - Command parsing and validation
- `MLSCPVocabulary` - File abbreviation management
- `InvalidSyntaxError` - Syntax error handling
- `ValidationError` - Semantic validation errors

### Key Functions

- `parse(command)` - Parse MLSCP command string
- `format_error_response()` - Format standardized error responses
- `validate_target_length()` - Validate target constraints
- `validate_line_number()` - Validate line number constraints

## Examples

See the [examples/](../examples/) directory for:

- **Basic usage patterns**
- **Integration examples** 
- **Performance benchmarks**
- **Error handling demos**

## Testing

See the [tests/](../tests/) directory for:

- **Grammar validation tests**
- **Parser correctness tests**
- **Performance benchmarks**
- **Error handling verification**

## Project Structure

```
mlscp/
├── docs/                    # Documentation
│   ├── QUICKSTART.md       # 5-minute setup guide
│   ├── protocol_definition.md
│   └── mlscp_grammar.abnf
├── src/mlscp/              # Core implementation
│   ├── core/               # Parser and grammar
│   ├── agents/             # Agent communication
│   └── tools/              # Utilities
├── tests/                  # Test suite
├── examples/               # Usage examples
├── benchmarks/             # Performance tests
└── scripts/                # Development tools
```

## Contributing

1. Read the [Protocol Definition](protocol_definition.md)
2. Check the [ABNF Grammar](mlscp_grammar.abnf)
3. Run tests: `pytest tests/ -v`
4. Follow code standards in [linting_fixes.md](linting_fixes.md)

## Support

- **Grammar Questions**: See [mlscp_grammar.abnf](mlscp_grammar.abnf)
- **API Questions**: See [examples/](../examples/)
- **Performance**: See [benchmarks/](../benchmarks/)
- **Issues**: Report on GitHub