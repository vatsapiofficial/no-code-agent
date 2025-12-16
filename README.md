# No-Code Agent System

A general-purpose agent capable of completing complex, long-horizon tasks. Supported by a multi-agent system, it can formulate expert-level solutions through multi-step planning, flexibly break down task requirements, and execute multiple sub-tasks to deliver the final result.

## Features

- **Multi-Agent Architecture**: Coordinate multiple specialized agents
- **Long-Horizon Planning**: Break down complex tasks into manageable steps
- **Flexible Task Execution**: Adapt to various task requirements
- **No-Code Interface**: User-friendly interface for task definition
- **API Integration**: Support for various AI services including Codestral
- **GitHub MCP Integration**: Full GitHub repository management via MCP server
- **GitHub Actions Automation**: Automated workflow setup and management
- **Issue & PR Management**: Create, manage, and track GitHub issues and pull requests

## Project Structure

```
no-code-agent/
├── src/
│   ├── agents/           # Individual agent implementations
│   ├── core/            # Core system components
│   ├── planners/        # Task planning modules
│   ├── executors/       # Task execution engines
│   └── utils/           # Utility functions
├── interface/           # Web interface components
├── config/             # Configuration files
├── tests/              # Test suites
├── docs/               # Documentation
└── examples/           # Usage examples
```

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure your API keys in `config/settings.yaml`

3. (Optional) Setup GitHub MCP integration:
```bash
# Install GitHub MCP server
python install_github_mcp.py

# Or manually install Node.js dependencies
npm install -g @modelcontextprotocol/server-github
```

4. Run the agent:
```bash
python main.py
```

## Configuration

Create your `config/settings.yaml`:

```yaml
api_keys:
  codestral: "your_codestral_api_key"
  github: "your_github_token"

agents:
  planner:
    type: "task_planner"
    model: "codestral"
  
  executor:
    type: "task_executor"
    model: "codestral"

logging:
  level: "INFO"
  file: "logs/agent.log"
```

## GitHub MCP Integration

The system includes full GitHub integration via the GitHub MCP server for complete repository management:

### Setup GitHub Integration

1. **Install GitHub MCP Server**:
```bash
python install_github_mcp.py
```

2. **Configure GitHub in settings.yaml**:
```yaml
github:
  enabled: true
  mcp_server:
    token: "your_github_token_here"
    default_repository: "your-default-repo"
    default_owner: "your-username"
```

3. **Test GitHub Integration**:
```bash
python cli.py github status
```

### GitHub Features

- **Repository Management**: Create, clone, and manage repositories
- **Issue Tracking**: Create, list, and manage issues
- **Pull Requests**: Create and manage pull requests
- **GitHub Actions**: Setup automated workflows
- **Project Management**: Create milestones and project boards
- **Analytics**: Repository statistics and insights

### CLI Usage

```bash
# Check GitHub status
python cli.py github status

# Create a repository
python cli.py github create-repo my-project --description "My new project"

# Create an issue
python cli.py github create-issue "Bug fix" "Description of the bug"

# Setup GitHub Actions workflow
python cli.py github setup-workflow --type python

# View repository analytics
python cli.py github analytics my-project
```

### Interactive Mode

```bash
python cli.py interactive

# Then use GitHub commands:
github-status
github-create-repo new-project
github-create-issue "Feature request" "Description"
github-analytics
```

## Usage Examples

### Basic Examples
See `examples/basic_usage.py` for core functionality examples.

### GitHub Integration Examples
See `examples/github_integration.py` for complete GitHub workflow examples:
- Repository creation and management
- Issue and PR automation
- GitHub Actions workflow setup
- Project analytics and insights
- End-to-end project automation

### Advanced Customization
See `examples/advanced_customization.py` for creating custom agents and extending the system.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License