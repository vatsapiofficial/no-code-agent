# Codestral Assistant

🤖 **Command-line coding assistant powered by Mistral's models for Termux**

A conversational interface to your codebase, allowing you to use natural language to explore, modify, and interact with your projects through a powerful set of tools.

![Codestral Assistant](https://img.shields.io/badge/Codestral-Assistant-blue)
![Python](https://img.shields.io/badge/Python-3.7%2B-blue)
![Termux](https://img.shields.io/badge/Termux-Optimized-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🚀 Features

### 🧠 AI-Powered Code Analysis
- **Natural Language Queries**: Ask questions about your code in plain English
- **Code Understanding**: Deep analysis of code structure and functionality
- **Quality Assessment**: Automated code quality and security analysis
- **Refactoring Suggestions**: AI-driven code improvement recommendations

### 🛠️ Comprehensive Tool Suite
- **File Operations**: Read, write, search, and refactor files
- **Git Integration**: Full Git repository management and analysis
- **Project Management**: Project scaffolding and structure analysis
- **Documentation Generation**: Automatic documentation creation
- **Search & Discovery**: Advanced codebase search capabilities

### 📱 Termux Optimized
- **Mobile-Friendly**: Optimized for Android Termux environment
- **Low Memory Usage**: Efficient resource management for limited devices
- **Terminal UI**: Clean, compact interface designed for mobile terminals
- **Performance Tuning**: Configurable for various device capabilities

### 🎯 Interactive Experience
- **Conversational Interface**: Chat-like interaction with your codebase
- **Command History**: Persistent command history with tab completion
- **Context Awareness**: Maintains project context throughout the session
- **Multi-Language Support**: Works with Python, JavaScript, Rust, Go, and more

## 📦 Installation

### Option 1: Direct Installation (Recommended for Termux)

```bash
# Clone the repository
git clone https://github.com/vatsapiofficial/codestral-assistant.git
cd codestral-assistant

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .

# Set your API key
export CODESTRAL_API_KEY="your_mistral_api_key_here"
```

### Option 2: Using the Installation Script

```bash
# Download and run the installation script
curl -sSL https://raw.githubusercontent.com/vatsapiofficial/codestral-assistant/main/install_termux.sh | bash
```

## ⚙️ Configuration

### Environment Variables

```bash
# Required: Your Mistral Codestral API key
export CODESTRAL_API_KEY="your_api_key_here"

# Optional: Model configuration
export CODESTRAL_MODEL="codestral-latest"
export CODESTRAL_BASE_URL="https://api.mistral.ai/v1"

# Optional: Termux optimizations
export TERMUX_MODE="true"
```

### Configuration File

Create `~/.codestral/config.yaml`:

```yaml
api:
  timeout: 30
  max_retries: 3
  rate_limit: 10

analysis:
  max_file_size: 10485760  # 10MB
  include_patterns:
    - "*.py"
    - "*.js"
    - "*.ts"
    - "*.java"
    - "*.cpp"
    - "*.c"
    - "*.h"
  exclude_patterns:
    - "*.pyc"
    - "__pycache__"
    - ".git"
    - "node_modules"

termux:
  memory_limit: 512  # MB
  cache_size: 100    # MB
  low_memory_mode: true
  compact_output: true
```

## 🎮 Usage

### Interactive Mode

Start a conversational session:

```bash
codestral --interactive
```

### Ask Questions About Code

```bash
# Analyze a specific file
codestral "What does this function do?" --file main.py

# Ask about a directory
codestral "Find all TODO comments in the project" --path ./src

# Get code explanations
codestral "Explain how the authentication system works"
```

### Search and Analysis

```bash
# Search for functions
codestral search --query "login" --type function

# Code quality analysis
codestral analyze --path ./src --report quality

# Security analysis
codestral analyze --path ./src --report security
```

### Project Management

```bash
# Create new projects
codestral init --type python --name "my-awesome-project"
codestral init --type javascript --name "web-app"
codestral init --type rust --name "system-tool"

# Analyze project structure
codestral analyze --path . --report detailed
```

### Git Integration

```bash
# Git operations
codestral git status
codestral git commit "Add new feature"
codestral git push

# Git history analysis
codestral git analyze --days 30
```

## 🎯 Examples

### Example 1: Code Understanding

```bash
$ codestral interactive
❓ Codestral> What does the main function do? --file main.py

🤔 The main function serves as the entry point of your application. Here's what it does:
1. Initializes the application configuration
2. Sets up logging
3. Parses command-line arguments
4. Starts the main application loop
5. Handles cleanup on exit

The function follows best practices with proper error handling and resource cleanup.
```

### Example 2: Code Quality Analysis

```bash
$ codestral analyze --path ./src --report quality

# Code Quality Report

## analysis.py
**Quality Score**: 85/100

**Strengths**:
- Good function documentation
- Consistent naming conventions
- Proper error handling

**Areas for Improvement**:
- Consider breaking down the main function (too many responsibilities)
- Add type hints for better maintainability
- Some functions could benefit from additional comments

**AI Assessment**:
The code shows good software engineering practices. The structure is clean and follows Python conventions. Consider implementing the single responsibility principle more strictly by breaking down complex functions.
```

### Example 3: Project Initialization

```bash
$ codestral init --type python --name "data-analyzer"

✅ Project created at ./data-analyzer

📁 Created files:
  - README.md
  - requirements.txt
  - main.py
  - .gitignore
  - src/__init__.py
  - tests/__init__.py
  - tests/test_main.py

🚀 Next steps:
  1. cd data-analyzer
  2. codestral ask 'How should I structure this project?'
  3. Start coding!
```

## 🏗️ Architecture

```
codestral-assistant/
├── cli.py                 # Main CLI entry point
├── core/                  # Core components
│   ├── config.py         # Configuration management
│   └── assistant.py      # AI assistant wrapper
├── tools/                 # Tool implementations
│   ├── file_ops.py       # File operations
│   ├── code_analysis.py  # Code analysis
│   ├── git_ops.py        # Git operations
│   └── project_manager.py # Project management
├── ui/                    # User interfaces
│   └── console.py        # Interactive console
├── utils/                 # Utilities
│   └── termux.py         # Termux optimizations
└── examples/              # Usage examples
```

## 🔧 Advanced Usage

### Custom Commands

Create custom commands by extending the tool system:

```python
from codestral_assistant.tools import FileOperationsTool

class CustomTool(FileOperationsTool):
    async def custom_analysis(self, path: str) -> str:
        # Your custom analysis logic
        return "Custom analysis result"
```

### Plugin System

The assistant supports plugins for extended functionality:

```python
# plugins/my_plugin.py
from codestral_assistant import Plugin

class MyPlugin(Plugin):
    name = "my-plugin"
    
    async def process_query(self, query: str) -> str:
        # Handle specific queries
        return "Plugin response"
```

### API Integration

Use the assistant programmatically:

```python
from codestral_assistant import CodestralAssistant, Config

# Initialize assistant
config = Config(api_key="your_key")
assistant = CodestralAssistant(config)

# Use directly
async with assistant:
    result = await assistant.analyze_code(
        code="def hello(): print('world')",
        question="What does this code do?"
    )
    print(result)
```

## 📱 Termux-Specific Features

### Mobile Optimizations
- **Memory Management**: Automatic memory limit detection and optimization
- **Cache Control**: Configurable cache size for limited storage
- **UI Adaptation**: Terminal-optimized interface for mobile screens
- **Performance Tuning**: Reduced concurrent operations for better responsiveness

### Termux Commands
```bash
# Install recommended Termux packages
codestral termux-packages

# Set memory limit
codestral optimize --memory 256

# Cleanup temporary files
codestral cleanup
```

### Android Integration
- **Shared Storage**: Access to Android file system
- **Notification**: Progress notifications for long operations
- **Widget Support**: Quick access widgets (planned)

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/

# Run with coverage
pytest --cov=codestral_assistant tests/
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup

```bash
# Clone and setup
git clone https://github.com/yourusername/codestral-assistant.git
cd codestral-assistant

# Install in development mode
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Run tests
pytest
```

## 📋 Roadmap

- [ ] **Language Support**: Expand to more programming languages
- [ ] **IDE Integration**: VS Code and other editor plugins
- [ ] **Web Interface**: Browser-based UI option
- [ ] **Team Features**: Collaborative coding assistance
- [ ] **Advanced Analytics**: Deeper code insights and metrics
- [ ] **Plugin Ecosystem**: Third-party plugin support
- [ ] **Mobile App**: Native Android application
- [ ] **Cloud Sync**: Cross-device project synchronization

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Mistral AI** for the powerful Codestral API
- **Termux Community** for mobile development tools
- **Open Source Community** for inspiration and contributions

## 📞 Support

- **Documentation**: [Wiki](https://github.com/vatsapiofficial/codestral-assistant/wiki)
- **Issues**: [GitHub Issues](https://github.com/vatsapiofficial/codestral-assistant/issues)
- **Discussions**: [GitHub Discussions](https://github.com/vatsapiofficial/codestral-assistant/discussions)
- **Email**: support@minimax.ai

---

<div align="center">

**Made with ❤️ by MiniMax Agent**

[⭐ Star this repo](https://github.com/vatsapiofficial/codestral-assistant) if you find it useful!

</div>