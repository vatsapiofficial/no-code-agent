#!/usr/bin/env python3
"""
Simple demonstration of Codestral Assistant core functionality.
This version works without complex package dependencies.
"""

import os
import sys
from pathlib import Path

def test_basic_functionality():
    """Test basic functionality without imports."""
    print("🤖 Codestral Assistant - Core Functionality Test")
    print("=" * 50)
    
    # Check file structure
    required_files = [
        "cli.py",
        "core/config.py", 
        "core/assistant.py",
        "tools/file_ops.py",
        "tools/code_analysis.py",
        "tools/git_ops.py",
        "tools/project_manager.py",
        "utils/termux.py",
        "ui/console.py",
        "requirements.txt",
        "setup.py",
        "README.md",
        "install_termux.sh"
    ]
    
    print("📁 Checking file structure:")
    missing_files = []
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path}")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n⚠️  Missing files: {missing_files}")
        return False
    
    # Check Python syntax
    print("\n🐍 Checking Python syntax:")
    python_files = list(Path(".").rglob("*.py"))
    syntax_errors = 0
    
    for py_file in python_files:
        try:
            with open(py_file, 'r') as f:
                compile(f.read(), str(py_file), 'exec')
            print(f"  ✅ {py_file}")
        except SyntaxError as e:
            print(f"  ❌ {py_file}: {e}")
            syntax_errors += 1
    
    if syntax_errors > 0:
        print(f"\n⚠️  Syntax errors found: {syntax_errors}")
        return False
    
    # Test basic imports
    print("\n📦 Testing basic imports:")
    sys.path.insert(0, 'src')
    
    try:
        from core.config import Config
        print("  ✅ Config module")
        
        config = Config()
        print("  ✅ Config creation")
        print(f"     Model: {config.model}")
        print(f"     Base URL: {config.base_url}")
        
    except Exception as e:
        print(f"  ❌ Config import failed: {e}")
        return False
    
    # Test Termux detection
    print("\n📱 Testing Termux functionality:")
    try:
        from utils.termux import TermuxOptimizer
        print("  ✅ Termux module")
        
        optimizer = TermuxOptimizer(config)
        print("  ✅ Termux optimizer creation")
        
        termux_info = optimizer.get_termux_info()
        print(f"  ✅ Termux detection: {termux_info.get('termux', False)}")
        
    except Exception as e:
        print(f"  ❌ Termux functionality failed: {e}")
        return False
    
    print("\n🎉 All core functionality tests passed!")
    return True

def show_usage_instructions():
    """Show usage instructions."""
    print("\n" + "=" * 50)
    print("📋 Usage Instructions:")
    print("=" * 50)
    
    print("\n🚀 Quick Start:")
    print("1. Set your API key:")
    print("   export CODESTRAL_API_KEY='your_mistral_api_key_here'")
    
    print("\n2. Install dependencies:")
    print("   pip install -r requirements.txt")
    
    print("\n3. Run the CLI:")
    print("   python cli.py --help")
    print("   python cli.py --interactive")
    
    print("\n4. Termux Installation:")
    print("   bash install_termux.sh")
    
    print("\n📚 Features:")
    print("• Interactive code assistance")
    print("• Git integration")
    print("• Project management")
    print("• Code analysis and documentation")
    print("• Termux optimization")
    print("• Multi-language support")
    
    print("\n💡 Examples:")
    print("   # Ask questions about code")
    print("   python cli.py 'What does this function do?' --file main.py")
    print("   ")
    print("   # Analyze codebase")
    print("   python cli.py analyze --path ./src")
    print("   ")
    print("   # Create new project")
    print("   python cli.py init --type python --name 'my-project'")

def main():
    """Main test function."""
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        show_usage_instructions()
        return
    
    success = test_basic_functionality()
    
    if success:
        print("\n✅ Codestral Assistant is ready to use!")
        show_usage_instructions()
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()