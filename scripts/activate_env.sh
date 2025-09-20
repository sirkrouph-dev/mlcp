#!/bin/bash
# Activate the MLSCP Python 3.10 virtual environment
echo "🐍 Activating MLSCP Python 3.10 virtual environment..."
source .venv/Scripts/activate
echo "✅ Virtual environment activated!"
echo ""
echo "Available MLSCP commands:"
echo "  python -m mlscp_cli --help"
echo "  python -m pytest tests/"
echo "  python comprehensive_final_demo.py"
echo ""
echo "To deactivate, type: deactivate"