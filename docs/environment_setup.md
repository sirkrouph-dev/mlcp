# MLSCP Development Environment Setup

This document explains how to set up and use the MLSCP development environment with Python 3.10 and VS Code.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+ installed on your system
- VS Code with Python extension
- Git

### Environment Setup

1. **Clone and Navigate to Project**
   ```bash
   git clone <repository-url>
   cd MLCP
   ```

2. **Activate Virtual Environment (Auto-configured)**
   
   **Windows (PowerShell):**
   ```powershell
   .\activate_env.bat
   ```
   
   **Unix/Linux/macOS:**
   ```bash
   ./activate_env.sh
   ```

3. **Open in VS Code**
   ```bash
   code .
   ```

The virtual environment will be automatically activated when you open VS Code thanks to the workspace settings.

## 🛠️ VS Code Configuration

The project includes pre-configured VS Code settings:

### `.vscode/settings.json`
- **Python Interpreter**: Automatically uses `.venv/Scripts/python.exe`
- **Auto-activation**: Virtual environment activates in integrated terminal
- **Testing**: Pytest configuration for running tests
- **Linting**: Code quality tools configured
- **Path Resolution**: PYTHONPATH set to workspace folder

### `.vscode/launch.json`
Pre-configured debug configurations:
- **Python: Current File** - Debug any Python file
- **MLSCP: Run Tests** - Run the test suite
- **MLSCP: Demo** - Run the comprehensive demo
- **MLSCP: CLI Help** - Show CLI help

## 📦 Installed Packages

The virtual environment includes:

### Core Dependencies
- `pyparsing>=3.0.0` - Parser utilities
- `jsonschema>=4.0.0` - JSON validation
- `click>=8.0.0` - CLI framework

### Development Tools
- `pytest>=7.0.0` - Testing framework
- `pytest-cov>=4.0.0` - Coverage reporting
- `pytest-mock>=3.10.0` - Mocking utilities
- `coverage[toml]>=7.0.0` - Coverage analysis

## 🧪 Testing the Setup

Run the environment test script:
```bash
python test_environment.py
```

This will verify:
- ✅ Python 3.10 virtual environment
- ✅ Package imports work correctly
- ✅ CLI commands function properly
- ✅ Test suite runs successfully

## 📋 Available Commands

### MLSCP CLI
```bash
# Parse a single command
python -m mlscp_cli parse "F+ config.json > + \"test\""

# Validate multiple commands
python -m mlscp_cli validate "F+ test.txt > + \"hello\"" "V? config > ?"

# Batch process commands from file
python -m mlscp_cli batch test_commands.txt

# Generate vocabulary (placeholder)
python -m mlscp_cli vocab --path . --extensions .py,.js
```

### Development Commands
```bash
# Run tests
python -m pytest tests/ -v

# Run tests with coverage
python -m pytest tests/ --cov=. --cov-report=html

# Run comprehensive demo
python comprehensive_final_demo.py

# Run environment tests
python test_environment.py
```

## 🔧 Manual Environment Activation

If you need to manually activate the virtual environment:

**Windows:**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Unix/Linux/macOS:**
```bash
source .venv/Scripts/activate  # On Windows with Git Bash
source .venv/bin/activate      # On Unix/Linux/macOS
```

## 📁 Project Structure

```
MLCP/
├── .venv/                     # Python 3.10 virtual environment
├── .vscode/                   # VS Code workspace settings
│   ├── settings.json         # Python interpreter and tool config
│   └── launch.json           # Debug configurations
├── tests/                     # Test suite
├── mlscp_parser.py           # Core MLSCP parser
├── mlscp_cli.py             # Command-line interface
├── comprehensive_final_demo.py # Full demo script
├── test_environment.py       # Environment verification
├── activate_env.bat          # Windows activation script
├── activate_env.sh           # Unix activation script
├── test_commands.txt         # Sample MLSCP commands
└── pyproject.toml           # Project configuration
```

## 🐛 Troubleshooting

### Common Issues

1. **Python 3.10 not found**
   ```bash
   py -3.10 --version  # Should show Python 3.10.x
   ```
   If not available, install Python 3.10 from python.org

2. **Virtual environment not activating in VS Code**
   - Close and reopen VS Code
   - Check that `.vscode/settings.json` exists
   - Manually select interpreter: Ctrl+Shift+P → "Python: Select Interpreter"

3. **Import errors**
   ```bash
   python test_environment.py  # Run diagnostics
   ```

4. **CLI command not found**
   ```bash
   python -m pip install -e .  # Reinstall in development mode
   ```

### Environment Reset

If you need to recreate the virtual environment:
```bash
# Remove existing environment
rm -rf .venv  # Unix/Linux/macOS
rmdir /s .venv  # Windows

# Recreate with Python 3.10
py -3.10 -m venv .venv  # Windows
python3.10 -m venv .venv  # Unix/Linux/macOS

# Reactivate and reinstall
.\activate_env.bat  # or ./activate_env.sh
python -m pip install -e .
```

## ✅ Success Indicators

When everything is working correctly:
- ✅ VS Code status bar shows: `Python 3.10.11 (.venv: venv)`
- ✅ Terminal prompt shows: `(.venv)`
- ✅ `python --version` returns `Python 3.10.11`
- ✅ `python -m mlscp_cli --help` shows CLI help
- ✅ `python -m pytest tests/` shows all tests passing
- ✅ `python test_environment.py` shows all tests passed

## 📚 Next Steps

1. **Learn MLSCP Syntax**: Review `mlscp_protocol_definition.md`
2. **Run Examples**: Try commands in `test_commands.txt`
3. **Explore Tests**: Check `tests/` for usage examples
4. **Run Demo**: Execute `python comprehensive_final_demo.py`
5. **Develop Features**: Use the configured debugging and testing setup

Happy coding with MLSCP! 🚀