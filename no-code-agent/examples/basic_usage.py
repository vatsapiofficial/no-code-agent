"""
Example usage of the No-Code Agent System
"""

import asyncio
import json
from pathlib import Path

# Add the project root to Python path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from src.core.agent_coordinator import AgentCoordinator
from config.settings import Settings


async def example_simple_task():
    """Example: Simple task execution"""
    print("=== Simple Task Example ===")
    
    # Initialize settings and coordinator
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        # Start the coordinator
        await coordinator.start()
        
        # Define a simple task
        task_description = "Create a Python function that calculates the factorial of a number"
        context = {"language": "python", "complexity": "basic"}
        
        # Execute the task
        result = await coordinator.process_task(task_description, context)
        
        print(f"Task completed successfully!")
        print(f"Final result: {result['final_result']['summary']}")
        
        # Print step-by-step results
        print("\nStep-by-step results:")
        for step in result['steps_executed']:
            print(f"  Step {step['step_number']}: {step['title']}")
            print(f"    Status: {step['status']}")
            if step['output']:
                print(f"    Output: {step['output']}")
        
    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_complex_task():
    """Example: Complex multi-step task"""
    print("\n=== Complex Task Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        # Define a complex task
        task_description = """
        Create a complete web application that:
        1. Has a user registration and login system
        2. Allows users to create and manage tasks
        3. Includes a dashboard showing task statistics
        4. Has a responsive design for mobile devices
        5. Includes proper error handling and validation
        """
        
        context = {
            "technology": "web",
            "features": ["auth", "tasks", "dashboard", "responsive"],
            "complexity": "advanced"
        }
        
        # Execute the complex task
        result = await coordinator.process_task(task_description, context)
        
        print(f"Complex task completed!")
        print(f"Execution summary:")
        summary = result['execution_summary']
        print(f"  Success rate: {summary['success_rate']:.1%}")
        print(f"  Steps executed: {summary['successful_steps']}")
        print(f"  Steps failed: {summary['failed_steps']}")
        print(f"  Total time: {summary['execution_time']:.1f} seconds")
        
    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_batch_tasks():
    """Example: Multiple tasks in sequence"""
    print("\n=== Batch Tasks Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        # Define multiple tasks
        tasks = [
            {
                "description": "Write a Python class for a bank account with deposit and withdraw methods",
                "context": {"language": "python", "type": "class"}
            },
            {
                "description": "Create a SQL query to find all users who made purchases in the last 30 days",
                "context": {"language": "sql", "type": "query"}
            },
            {
                "description": "Design a REST API endpoint for user authentication",
                "context": {"language": "python", "type": "api", "framework": "flask"}
            }
        ]
        
        # Execute tasks sequentially
        results = []
        for i, task in enumerate(tasks, 1):
            print(f"\nExecuting task {i}/{len(tasks)}: {task['description'][:50]}...")
            
            result = await coordinator.process_task(task['description'], task['context'])
            results.append(result)
            
            print(f"  Completed with {result['execution_summary']['success_rate']:.1%} success rate")
        
        print(f"\nBatch execution completed!")
        print(f"Total tasks: {len(tasks)}")
        print(f"Successful tasks: {sum(1 for r in results if r['status'] == 'completed')}")
        
    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_task_with_custom_context():
    """Example: Task with custom context and monitoring"""
    print("\n=== Custom Context Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        # Define task with rich context
        task_description = "Analyze the performance of the following code and suggest optimizations"
        
        context = {
            "code": """
def slow_function(n):
    result = 0
    for i in range(n):
        for j in range(n):
            result += i * j
    return result
            """,
            "analysis_type": "performance",
            "output_format": "detailed",
            "include_examples": True
        }
        
        # Execute with monitoring
        print("Starting task with performance monitoring...")
        
        result = await coordinator.process_task(task_description, context)
        
        print("Task completed!")
        print(f"Final analysis: {result['final_result']['summary']}")
        
        # Check task history
        history = coordinator.get_task_history()
        print(f"Total tasks in history: {len(history)}")
        
    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        await coordinator.shutdown()


async def main():
    """Run all examples"""
    print("No-Code Agent System Examples")
    print("=" * 50)
    
    # Check if config exists
    config_path = Path("config/settings.yaml")
    if not config_path.exists():
        print("Warning: config/settings.yaml not found.")
        print("Please copy config/settings.yaml.template to config/settings.yaml")
        print("and add your API keys before running examples.")
        return
    
    # Run examples
    await example_simple_task()
    await example_complex_task()
    await example_batch_tasks()
    await example_task_with_custom_context()
    
    print("\nAll examples completed!")


if __name__ == "__main__":
    # Run the examples
    asyncio.run(main())