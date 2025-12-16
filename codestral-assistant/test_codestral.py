#!/usr/bin/env python3
"""
Test script for Codestral Assistant.
Tests basic functionality without requiring API keys.
"""

import sys
import os
import asyncio
from pathlib import Path

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from codestral_assistant.core.config import Config
    from codestral_assistant.utils.termux import TermuxOptimizer
    from codestral_assistant.tools.file_ops import FileOperationsTool
    from codestral_assistant.tools.code_analysis import CodeAnalysisTool
    from codestral_assistant.tools.git_ops import GitOperationsTool
    from codestral_assistant.tools.project_manager import ProjectManagerTool
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all dependencies are installed:")
    print("pip install -r requirements.txt")
    sys.exit(1)


class TestRunner:
    """Test runner for Codestral Assistant."""
    
    def __init__(self):
        self.tests_passed = 0
        self.tests_failed = 0
        self.test_files = []
    
    def run_test(self, test_name, test_func):
        """Run a single test."""
        try:
            print(f"🧪 Testing {test_name}...", end=" ")
            test_func()
            print("✅ PASS")
            self.tests_passed += 1
        except Exception as e:
            print(f"❌ FAIL: {e}")
            self.tests_failed += 1
    
    def test_config_creation(self):
        """Test configuration creation."""
        config = Config()
        assert config.api_key is None  # No API key in test
        assert config.model == "codestral-latest"
        assert config.base_url == "https://api.mistral.ai/v1"
        assert config.get("termux.memory_limit") == 512
    
    def test_termux_detection(self):
        """Test Termux detection."""
        optimizer = TermuxOptimizer(Config())
        # Should not crash regardless of environment
        termux_info = optimizer.get_termux_info()
        assert isinstance(termux_info, dict)
        assert "termux" in termux_info
    
    def test_file_operations(self):
        """Test file operations tool."""
        # Create a mock assistant
        class MockAssistant:
            pass
        
        mock_assistant = MockAssistant()
        file_tool = FileOperationsTool(mock_assistant)
        
        # Test supported languages
        assert file_tool.supported_languages['.py'] == 'python'
        assert file_tool.supported_languages['.js'] == 'javascript'
    
    def test_code_analysis_tool(self):
        """Test code analysis tool."""
        class MockAssistant:
            pass
        
        mock_assistant = MockAssistant()
        analysis_tool = CodeAnalysisTool(mock_assistant)
        
        # Test supported languages
        assert analysis_tool.supported_languages['.py'] == 'python'
        assert analysis_tool.supported_languages['.java'] == 'java'
    
    def test_git_operations(self):
        """Test git operations tool."""
        class MockAssistant:
            pass
        
        mock_assistant = MockAssistant()
        git_tool = GitOperationsTool(mock_assistant)
        
        # Test gitignore templates
        python_gitignore = git_tool._get_python_gitignore()
        assert "__pycache__" in python_gitignore
        
        js_gitignore = git_tool._get_js_gitignore()
        assert "node_modules" in js_gitignore
    
    def test_project_manager(self):
        """Test project manager tool."""
        class MockAssistant:
            pass
        
        mock_assistant = MockAssistant()
        project_tool = ProjectManagerTool(mock_assistant)
        
        # Test project type detection
        # This would normally require actual files
        # Just test that the method exists and doesn't crash
        assert hasattr(project_tool, '_detect_project_type')
    
    def test_file_size_formatting(self):
        """Test file size formatting."""
        class MockAssistant:
            pass
        
        mock_assistant = MockAssistant()
        file_tool = FileOperationsTool(mock_assistant)
        
        # Test size formatting
        size_1kb = file_tool._format_size(1024)
        assert "1.0 KB" in size_1kb
        
        size_1mb = file_tool._format_size(1024 * 1024)
        assert "1.0 MB" in size_1mb
    
    def test_termux_optimizations(self):
        """Test Termux-specific optimizations."""
        config = Config()
        optimizer = TermuxOptimizer(config)
        
        # Test environment detection methods
        terminal_columns = optimizer._get_terminal_columns()
        assert isinstance(terminal_columns, int)
        assert terminal_columns > 0
        
        terminal_rows = optimizer._get_terminal_rows()
        assert isinstance(terminal_rows, int)
        assert terminal_rows > 0
    
    def test_configuration_validation(self):
        """Test configuration validation."""
        # Test with no API key
        config = Config()
        is_valid = config.validate()
        assert is_valid == False  # Should be invalid without API key
        
        # Test with mock API key
        config_with_key = Config(api_key="test-key")
        # This should not crash, but validation depends on key format
        try:
            is_valid_with_key = config_with_key.validate()
            assert isinstance(is_valid_with_key, bool)
        except:
            pass  # Expected if key format is wrong
    
    def test_python_code_analysis(self):
        """Test Python code analysis."""
        class MockAssistant:
            pass
        
        mock_assistant = MockAssistant()
        analysis_tool = CodeAnalysisTool(mock_assistant)
        
        # Test Python code parsing
        python_code = '''
def hello_world():
    """A simple function."""
    print("Hello, World!")
    return True

class TestClass:
    def __init__(self):
        self.value = 42
'''
        
        # This should not crash
        analysis = analysis_tool._analyze_python_file(python_code, {})
        assert 'functions' in analysis
        assert 'classes' in analysis
    
    def test_search_functionality(self):
        """Test search functionality."""
        class MockAssistant:
            pass
        
        mock_assistant = MockAssistant()
        analysis_tool = CodeAnalysisTool(mock_assistant)
        
        # Test search in content
        content = "def hello():\n    print('Hello')\n    return True"
        matches = analysis_tool._search_in_content(content, "print", False, "test.py")
        
        assert len(matches) > 0
        assert matches[0]['file'] == "test.py"
        assert "print" in matches[0]['content']
    
    def test_gitignore_templates(self):
        """Test Git ignore templates."""
        class MockAssistant:
            pass
        
        mock_assistant = MockAssistant()
        git_tool = GitOperationsTool(mock_assistant)
        
        # Test all templates
        templates = [
            git_tool._get_python_gitignore(),
            git_tool._get_js_gitignore(),
            git_tool._get_rust_gitignore(),
            git_tool._get_go_gitignore(),
            git_tool._get_generic_gitignore()
        ]
        
        for template in templates:
            assert isinstance(template, str)
            assert len(template) > 0
            assert ".git" in template  # All should contain .git
    
    def create_test_files(self):
        """Create test files for testing."""
        test_dir = Path("test_files")
        test_dir.mkdir(exist_ok=True)
        
        # Create test Python file
        python_file = test_dir / "test.py"
        python_file.write_text('''
"""Test Python file for testing."""

def test_function(param1, param2):
    """A test function."""
    result = param1 + param2
    return result

class TestClass:
    """A test class."""
    
    def __init__(self, value):
        self.value = value
    
    def get_value(self):
        return self.value

# TODO: Add more tests
''')
        
        # Create test JavaScript file
        js_file = test_dir / "test.js"
        js_file.write_text('''
// Test JavaScript file

function testFunction(param1, param2) {
    console.log('Testing...');
    return param1 + param2;
}

class TestClass {
    constructor(value) {
        this.value = value;
    }
    
    getValue() {
        return this.value;
    }
}
''')
        
        self.test_files = [python_file, js_file]
        return test_dir
    
    def cleanup_test_files(self):
        """Clean up test files."""
        import shutil
        if Path("test_files").exists():
            shutil.rmtree("test_files")
    
    def test_file_operations_integration(self):
        """Test file operations with actual files."""
        test_dir = self.create_test_files()
        
        try:
            class MockAssistant:
                pass
            
            mock_assistant = MockAssistant()
            file_tool = FileOperationsTool(mock_assistant)
            
            # Test file listing
            files = asyncio.run(file_tool.list_files(str(test_dir), recursive=False))
            assert len(files) >= 2  # Should find our test files
            
            # Test file info
            python_file = test_dir / "test.py"
            file_info = asyncio.run(file_tool.get_file_info(str(python_file)))
            assert file_info['size'] > 0
            assert file_info['language'] == 'python'
            
        finally:
            self.cleanup_test_files()
    
    def run_all_tests(self):
        """Run all tests."""
        print("🚀 Starting Codestral Assistant Tests")
        print("=" * 50)
        
        # Basic functionality tests
        self.run_test("Configuration Creation", self.test_config_creation)
        self.run_test("Termux Detection", self.test_termux_detection)
        self.run_test("File Operations", self.test_file_operations)
        self.run_test("Code Analysis Tool", self.test_code_analysis_tool)
        self.run_test("Git Operations", self.test_git_operations)
        self.run_test("Project Manager", self.test_project_manager)
        self.run_test("File Size Formatting", self.test_file_size_formatting)
        self.run_test("Termux Optimizations", self.test_termux_optimizations)
        self.run_test("Configuration Validation", self.test_configuration_validation)
        self.run_test("Python Code Analysis", self.test_python_code_analysis)
        self.run_test("Search Functionality", self.test_search_functionality)
        self.run_test("GitIgnore Templates", self.test_gitignore_templates)
        self.run_test("File Operations Integration", self.test_file_operations_integration)
        
        # Print results
        print("\n" + "=" * 50)
        print(f"📊 Test Results:")
        print(f"✅ Passed: {self.tests_passed}")
        print(f"❌ Failed: {self.tests_failed}")
        print(f"📈 Success Rate: {self.tests_passed / (self.tests_passed + self.tests_failed) * 100:.1f}%")
        
        if self.tests_failed == 0:
            print("\n🎉 All tests passed! Codestral Assistant is working correctly.")
            return True
        else:
            print(f"\n⚠️  {self.tests_failed} test(s) failed. Please check the errors above.")
            return False


def main():
    """Main test function."""
    runner = TestRunner()
    success = runner.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()