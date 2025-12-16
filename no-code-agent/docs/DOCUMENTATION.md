# No-Code Agent System Documentation

## Overview

The No-Code Agent System is a general-purpose agent capable of completing complex, long-horizon tasks. It features a multi-agent architecture that can formulate expert-level solutions through multi-step planning, flexibly break down task requirements, and execute multiple sub-tasks to deliver final results.

## Key Features

- **Multi-Agent Architecture**: Coordinate multiple specialized agents
- **Long-Horizon Planning**: Break down complex tasks into manageable steps
- **Flexible Task Execution**: Adapt to various task requirements
- **No-Code Interface**: User-friendly interface for task definition
- **API Integration**: Support for various AI services including Codestral
- **Extensible Design**: Easy to add custom agents and functionality

## Architecture

### Core Components

1. **AgentCoordinator**: Manages multiple agents and coordinates their activities
2. **TaskManager**: Handles task lifecycle, persistence, and monitoring
3. **TaskPlanner**: Breaks down complex tasks into detailed steps
4. **TaskExecutor**: Executes planned tasks step by step
5. **AIClient**: Handles communication with AI services

### Agent Types

- **Task Planner**: Analyzes tasks and creates detailed execution plans
- **Task Executor**: Performs actual task execution based on plans
- **Custom Agents**: Can be extended for specific domains (code review, data analysis, etc.)

## Installation

### Prerequisites

- Python 3.8 or higher
- pip or uv for package management

### Setup

1. **Clone or create the project structure**:
```bash
# Create project directory
mkdir no-code-agent
cd no-code-agent

# Create the directory structure as shown in the README
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure API keys**:
```bash
# Copy the template configuration
cp config/settings.yaml.template config/settings.yaml

# Edit config/settings.yaml and add your API keys
```

4. **Test the installation**:
```bash
python examples/basic_usage.py
```

## Configuration

### API Keys

Add your API keys to `config/settings.yaml`:

```yaml
api_keys:
  codestral: "your_codestral_api_key_here"
  github: "your_github_token_here"  # Optional
```

### Agent Configuration

Configure agent behavior:

```yaml
agents:
  planner:
    type: "task_planner"
    model: "codestral"
    max_iterations: 10
    temperature: 0.7
    
  executor:
    type: "task_executor"
    model: "codestral"
    timeout: 300
    temperature: 0.3
```

### Logging Configuration

Set up logging:

```yaml
logging:
  level: "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
  file: "logs/agent.log"
  max_size_mb: 10
```

## Usage

### Basic Usage

```python
import asyncio
from src.core.agent_coordinator import AgentCoordinator
from config.settings import Settings

async def main():
    # Initialize
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        # Start the coordinator
        await coordinator.start()
        
        # Execute a task
        result = await coordinator.process_task(
            task_description="Create a Python function to calculate fibonacci numbers",
            context={"language": "python", "type": "function"}
        )
        
        print(f"Task completed: {result['final_result']['summary']}")
        
    finally:
        await coordinator.shutdown()

# Run the task
asyncio.run(main())
```

### Advanced Usage

#### Custom Agents

Create custom agents by extending the BaseAgent class:

```python
from src.core.base_agent import BaseAgent

class MyCustomAgent(BaseAgent):
    def __init__(self, config, settings):
        super().__init__(config, settings)
        # Initialize your agent
        
    async def initialize(self):
        # Setup your agent
        pass
        
    async def process(self, input_data):
        # Process input and return results
        return {"result": "processed"}
        
    async def shutdown(self):
        # Cleanup resources
        pass
```

#### Task Management

```python
from src.core.task_manager import TaskManager

# Create tasks
task_manager = TaskManager(settings)

# Create a new task
task_id = await task_manager.create_task({
    "title": "Data Analysis",
    "description": "Analyze sales data",
    "priority": "high"
})

# Add to execution queue
await task_manager.add_to_queue(task_id, "high")

# Get next task from queue
next_task = await task_manager.get_next_task()
```

#### Batch Processing

```python
# Process multiple tasks
tasks = [
    {"description": "Task 1", "context": {"type": "code"}},
    {"description": "Task 2", "context": {"type": "analysis"}},
    {"description": "Task 3", "context": {"type": "documentation"}}
]

results = []
for task in tasks:
    result = await coordinator.process_task(
        task["description"], 
        task["context"]
    )
    results.append(result)
```

## Examples

### Code Analysis Example

```python
result = await coordinator.process_task(
    task_description="""
    Analyze this Python code for performance issues:
    
    def slow_function(n):
        result = 0
        for i in range(n):
            for j in range(n):
                result += i * j
        return result
    """,
    context={
        "analysis_type": "performance",
        "language": "python"
    }
)
```

### Web Development Example

```python
result = await coordinator.process_task(
    task_description="""
    Create a complete web application that:
    1. Has user registration and login
    2. Allows creating and managing tasks
    3. Shows a dashboard with statistics
    4. Is responsive for mobile devices
    """,
    context={
        "technology": "web",
        "features": ["auth", "tasks", "dashboard"],
        "framework": "flask"
    }
)
```

## API Reference

### AgentCoordinator

Main class for coordinating multiple agents.

#### Methods

- `async start()`: Initialize and start the coordinator
- `async process_task(task_description, context)`: Process a task
- `async shutdown()`: Shutdown the coordinator gracefully
- `get_active_tasks()`: Get currently active tasks
- `get_task_history()`: Get execution history

### TaskManager

Manages task lifecycle and persistence.

#### Methods

- `async create_task(task_data)`: Create a new task
- `async get_task(task_id)`: Get task by ID
- `async update_task(task_id, updates)`: Update task
- `async delete_task(task_id)`: Delete a task
- `async list_tasks(status, limit)`: List tasks
- `async add_to_queue(task_id, priority)`: Add to execution queue

### AIClient

Handles communication with AI services.

#### Methods

- `async chat_completion(prompt, max_tokens, temperature)`: Send chat request
- `async fim_completion(prompt, max_tokens, temperature)`: Send FIM request
- `async generate_code(task_description, language)`: Generate code
- `async analyze_code(code, analysis_type)`: Analyze code
- `async explain_concept(concept, context)`: Explain concepts

## Customization

### Adding Custom Agents

1. **Create agent class**:
```python
from src.core.base_agent import BaseAgent

class MyAgent(BaseAgent):
    async def initialize(self):
        # Setup
        pass
        
    async def process(self, input_data):
        # Your logic
        return result
```

2. **Register with coordinator**:
```python
coordinator.agents['my_agent'] = MyAgent(config, settings)
await coordinator.agents['my_agent'].start()
```

### Extending AI Client

Add support for new AI services:

```python
class ExtendedAIClient(AIClient):
    async def new_service_completion(self, prompt):
        # Implementation for new service
        pass
```

### Custom Validation

Extend validation for your specific needs:

```python
from src.utils.validation import Validator

class CustomValidator(Validator):
    @staticmethod
    def validate_my_custom_field(value):
        # Your validation logic
        return []
```

## Performance Considerations

### Optimization Tips

1. **Batch Processing**: Process multiple similar tasks together
2. **Caching**: Enable caching for repeated operations
3. **Resource Management**: Properly shutdown agents after use
4. **Queue Management**: Use task queues for high-volume processing

### Monitoring

Monitor system performance:

```python
# Check agent status
for agent_name, agent in coordinator.agents.items():
    status = agent.get_status()
    print(f"{agent_name}: {status['is_running']}")

# Check task queue
queue_status = await task_manager.get_queue_status()
print(f"Queued tasks: {queue_status['total_queued']}")
```

## Troubleshooting

### Common Issues

1. **API Key Errors**: Ensure API keys are correctly configured
2. **Network Issues**: Check internet connectivity for AI service calls
3. **Memory Usage**: Monitor memory usage for large tasks
4. **Timeout Issues**: Adjust timeout settings for complex tasks

### Debug Mode

Enable debug logging:

```yaml
logging:
  level: "DEBUG"
```

### Health Checks

Check system health:

```python
health = await ai_client.health_check()
print(f"System health: {health['status']}")
```

## Contributing

### Development Setup

1. Install development dependencies:
```bash
pip install -r requirements-dev.txt
```

2. Run tests:
```bash
pytest tests/
```

3. Code formatting:
```bash
black src/ tests/ examples/
```

4. Linting:
```bash
flake8 src/ tests/ examples/
```

### Adding Features

1. Create feature branch
2. Add tests for new functionality
3. Update documentation
4. Submit pull request

## License

MIT License - See LICENSE file for details.

## Support

For support and questions:

1. Check the examples in the `examples/` directory
2. Review the test suite for usage patterns
3. Check the API documentation
4. Create an issue for bugs or feature requests

## Changelog

### Version 1.0.0

- Initial release
- Core multi-agent system
- Task planning and execution
- Codestral integration
- Custom agent support
- Comprehensive test suite