# No-Code Agent System

A general-purpose agent capable of completing complex, long-horizon tasks. Supported by a multi-agent system, it can formulate expert-level solutions through multi-step planning, flexibly break down task requirements, and execute multiple sub-tasks to deliver the final result.

## Features

- **Multi-Agent Architecture**: Coordinate multiple specialized agents
- **Long-Horizon Planning**: Break down complex tasks into manageable steps
- **Flexible Task Execution**: Adapt to various task requirements
- **No-Code Interface**: User-friendly interface for task definition
- **API Integration**: Support for various AI services including Codestral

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

3. Run the agent:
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

## Usage Examples

See the `examples/` directory for detailed usage examples.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License