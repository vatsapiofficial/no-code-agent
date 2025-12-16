#!/usr/bin/env python3
"""
Simple CLI test for Codestral Assistant without package dependencies.
Tests core functionality that works standalone.
"""

import sys
import os
import asyncio

# Add src to Python path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from core.config import Config
    from utils.termux import TermuxOptimizer
    from tools.file_ops import FileOperationsTool
    print("✅ All imports successful")
    
    # Test configuration
    config = Config()
    print(f"✅ Config created - Model: {config.model}")
    
    # Test Termux optimizer
    optimizer = TermuxOptimizer(config)
    termux_info = optimizer.get_termux_info()
    print(f"✅ Termux detection - Termux: {termux_info.get('termux', False)}")
    
    # Test file operations
    file_tool = FileOperationsTool(None)  # Mock assistant
    print(f"✅ File operations - Supported languages: {len(file_tool.supported_languages)}")
    
    print("\n🎉 Codestral Assistant core functionality verified!")
    print("\nTo use the full CLI:")
    print("export CODESTRAL_API_KEY='your_api_key_here'")
    print("python cli.py --help")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)