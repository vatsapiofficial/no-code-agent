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
- **Browser Automation**: Chrome DevTools and Playwright MCP integration
- **Mobile Optimization**: Termux and lightweight device compatibility
- **Cross-Platform Support**: Works on desktop, mobile, and terminal environments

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

## Browser Automation

The system includes comprehensive browser automation capabilities through Chrome DevTools and Playwright MCP integrations, optimized for both desktop and mobile environments.

### Setup Browser Automation

1. **Install MCP Servers**:
```bash
python install_mcp_servers.py
```

2. **Configure Browser in settings.yaml**:
```yaml
browser:
  enabled: true
  mobile_optimization: true
  termux_mode: false
  headless: true
  viewport:
    width: 1920
    height: 1080

chrome_devtools:
  enabled: true
  remote_debugging_port: 9222
  headless: true

playwright:
  enabled: true
  browser_type: "chromium"
  headless: true
  mobile_emulation: false

mobile:
  termux_compatible: true
  low_memory_mode: true
  optimized_ui: true
```

### Browser Automation Features

#### Chrome DevTools MCP Agent
- **Browser Control**: Direct Chrome DevTools protocol integration
- **Accessibility Tree**: Screen reader compatible automation
- **Performance Monitoring**: Real-time browser performance metrics
- **Network Analysis**: Request/response monitoring and debugging
- **Console Management**: JavaScript console access and error handling

#### Playwright MCP Agent
- **Cross-Browser Support**: Chromium, Firefox, and WebKit
- **Mobile Simulation**: Device emulation for mobile testing
- **Screenshots & Videos**: Automated visual capture
- **PDF Generation**: Page to PDF conversion
- **Network Interception**: Request/response manipulation

#### Mobile & Termux Optimization
- **Resource Management**: Optimized for low-memory devices
- **Terminal UI**: Text-based interface for terminal environments
- **Android Termux**: Full compatibility with Termux on Android
- **Lightweight Mode**: Reduced resource consumption for mobile devices

### CLI Usage

```bash
# Browser automation commands
python cli.py browser --help

# Start browser session
python cli.py browser start --url "https://example.com"

# Take screenshot
python cli.py browser screenshot --output "screenshot.png"

# Run automation script
python cli.py browser run-script examples/browser_automation.py

# Mobile-specific commands
python cli.py browser mobile-test --device "iPhone 12"

# Interactive browser mode
python cli.py browser interactive
```

### Browser Automation Examples

See `examples/browser_automation.py` for comprehensive examples:
- Web scraping and data extraction
- Form automation and submission
- Multi-page workflow automation
- Mobile testing and responsive design
- Performance monitoring and analysis
- Termux-specific automation scripts

### Advanced Browser Features

#### Accessibility Tree Automation
```python
# Access elements via accessibility tree (screen reader compatible)
agent = BrowserAutomationAgent()
await agent.connect()

# Find elements by accessibility attributes
button = await agent.find_element_by_accessibility("Submit Button")
await button.click()

# Get page structure
tree = await agent.get_accessibility_tree()
print(tree)
```

#### Mobile Emulation
```python
# Enable mobile device simulation
await agent.enable_mobile_emulation("iPhone 12")

# Simulate touch interactions
await agent.tap_element(element)
await agent.swipe(from_x, from_y, to_x, to_y)
```

#### Performance Monitoring
```python
# Monitor page performance
metrics = await agent.get_performance_metrics()
print(f"Load time: {metrics['loadTime']}ms")
print(f"Memory usage: {metrics['memory']}MB")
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

### Browser Automation Examples
See `examples/browser_automation.py` for comprehensive browser automation examples:
- Web scraping and data extraction
- Form automation and submission
- Multi-page workflow automation
- Mobile testing and responsive design
- Performance monitoring and analysis
- Termux-specific automation scripts
- Accessibility tree automation
- Cross-browser testing workflows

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