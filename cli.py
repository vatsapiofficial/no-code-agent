#!/usr/bin/env python3
"""
Command Line Interface for the No-Code Agent System
"""

import asyncio
import argparse
import json
import sys
from pathlib import Path

# Add the project root to Python path
sys.path.append(str(Path(__file__).parent))

from src.core.agent_coordinator import AgentCoordinator
from src.core.task_manager import TaskManager
from config.settings import Settings
from src.utils.ai_client import AIClient


class AgentCLI:
    """Command Line Interface for the No-Code Agent System"""
    
    def __init__(self):
        self.settings = None
        self.coordinator = None
        self.task_manager = None
    
    async def initialize(self):
        """Initialize the CLI"""
        try:
            self.settings = Settings("config/settings.yaml")
            self.coordinator = AgentCoordinator(self.settings)
            self.task_manager = TaskManager(self.settings)
            await self.coordinator.start()
            print("✅ Agent system initialized")
        except Exception as e:
            print(f"❌ Failed to initialize: {e}")
            sys.exit(1)
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.coordinator:
            await self.coordinator.shutdown()
    
    async def run_task(self, description: str, context_file: str = None):
        """Run a single task"""
        print(f"🚀 Running task: {description}")
        
        context = {}
        if context_file:
            try:
                with open(context_file, 'r') as f:
                    context = json.load(f)
                print(f"📁 Loaded context from {context_file}")
            except Exception as e:
                print(f"⚠️  Failed to load context: {e}")
        
        try:
            result = await self.coordinator.process_task(description, context)
            
            print(f"\n📊 Task completed!")
            print(f"Status: {result['status']}")
            
            if result.get('execution_summary'):
                summary = result['execution_summary']
                print(f"Success rate: {summary['success_rate']:.1%}")
                print(f"Steps executed: {summary['successful_steps']}")
                print(f"Steps failed: {summary['failed_steps']}")
            
            if result.get('final_result'):
                print(f"\n📝 Final Result:")
                print(result['final_result']['summary'])
            
        except Exception as e:
            print(f"❌ Task failed: {e}")
    
    async def list_tasks(self, status: str = None, limit: int = 10):
        """List tasks"""
        try:
            tasks = await self.task_manager.list_tasks(status, limit)
            
            if not tasks:
                print("No tasks found")
                return
            
            print(f"📋 Found {len(tasks)} tasks:")
            for task in tasks:
                print(f"  {task['id'][:8]} - {task['title']} ({task['status']})")
                
        except Exception as e:
            print(f"❌ Failed to list tasks: {e}")
    
    async def create_task(self, title: str, description: str, priority: str = "medium"):
        """Create a new task"""
        try:
            task_data = {
                'title': title,
                'description': description,
                'priority': priority
            }
            
            task_id = await self.task_manager.create_task(task_data)
            print(f"✅ Task created: {task_id}")
            print(f"Title: {title}")
            print(f"Priority: {priority}")
            
        except Exception as e:
            print(f"❌ Failed to create task: {e}")
    
    async def show_task(self, task_id: str):
        """Show task details"""
        try:
            task = await self.task_manager.get_task(task_id)
            
            if not task:
                print(f"❌ Task {task_id} not found")
                return
            
            print(f"📋 Task Details:")
            print(f"ID: {task['id']}")
            print(f"Title: {task['title']}")
            print(f"Description: {task['description']}")
            print(f"Status: {task['status']}")
            print(f"Priority: {task['priority']}")
            print(f"Created: {task['created_at']}")
            print(f"Updated: {task['updated_at']}")
            
        except Exception as e:
            print(f"❌ Failed to get task details: {e}")
    
    async def queue_status(self):
        """Show queue status"""
        try:
            status = await self.task_manager.get_queue_status()
            
            print(f"📊 Queue Status:")
            print(f"Total queued: {status['total_queued']}")
            print(f"High priority: {status['priority_breakdown']['high']}")
            print(f"Normal priority: {status['priority_breakdown']['normal']}")
            print(f"Low priority: {status['priority_breakdown']['low']}")
            
            if status['queue']:
                print(f"\n📝 Queued Tasks:")
                for item in status['queue'][:5]:  # Show first 5
                    task = await self.task_manager.get_task(item['task_id'])
                    if task:
                        print(f"  {task['title']} ({item['priority']})")
            
        except Exception as e:
            print(f"❌ Failed to get queue status: {e}")
    
    async def health_check(self):
        """Perform health check"""
        print("🔍 Performing health check...")
        
        # Check AI client
        try:
            ai_client = AIClient(self.settings)
            health = await ai_client.health_check()
            
            print(f"AI Service: {health['status']}")
            if health['status'] == 'unhealthy':
                print(f"Reason: {health['reason']}")
            
        except Exception as e:
            print(f"❌ AI client check failed: {e}")
        
        # Check configuration
        try:
            api_key = self.settings.get_api_key('codestral')
            if api_key:
                print("✅ Codestral API key configured")
            else:
                print("⚠️  Codestral API key not configured")
        except Exception as e:
            print(f"❌ Configuration check failed: {e}")
        
        # Check directories
        dirs_to_check = ['logs', 'data', 'temp']
        for dir_name in dirs_to_check:
            if Path(dir_name).exists():
                print(f"✅ Directory {dir_name} exists")
            else:
                print(f"⚠️  Directory {dir_name} missing")
    
    async def interactive_mode(self):
        """Enter interactive mode"""
        print("🎯 Interactive Mode - Type 'help' for commands")
        print("-" * 50)
        
        while True:
            try:
                command = input("\n> ").strip()
                
                if not command:
                    continue
                
                if command.lower() in ['exit', 'quit', 'q']:
                    break
                
                if command.lower() == 'help':
                    self.show_interactive_help()
                    continue
                
                # Parse simple commands
                if command.startswith('run '):
                    description = command[4:].strip()
                    if description:
                        await self.run_task(description)
                    else:
                        print("Please provide a task description")
                
                elif command.startswith('create '):
                    parts = command[7:].split(' ', 1)
                    if len(parts) == 2:
                        await self.create_task(parts[0], parts[1])
                    else:
                        print("Usage: create <title> <description>")
                
                elif command.startswith('show '):
                    task_id = command[5:].strip()
                    if task_id:
                        await self.show_task(task_id)
                    else:
                        print("Please provide a task ID")
                
                elif command == 'list':
                    await self.list_tasks()
                
                elif command == 'queue':
                    await self.queue_status()
                
                elif command == 'health':
                    await self.health_check()
                
                else:
                    print(f"Unknown command: {command}")
                    print("Type 'help' for available commands")
            
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def show_interactive_help(self):
        """Show interactive mode help"""
        print("""
Available commands:
  run <description>     - Run a task
  create <title> <desc> - Create a new task
  show <task_id>        - Show task details
  list                  - List all tasks
  queue                 - Show queue status
  health                - Perform health check
  help                  - Show this help
  exit/quit/q           - Exit interactive mode
        """)


async def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="No-Code Agent System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s run "Create a Python function to calculate fibonacci numbers"
  %(prog)s create "Data Analysis" "Analyze sales data for Q1" --priority high
  %(prog)s list --status pending
  %(prog)s interactive
  %(prog)s health
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Run a task')
    run_parser.add_argument('description', help='Task description')
    run_parser.add_argument('--context', help='JSON file with context data')
    
    # Create command
    create_parser = subparsers.add_parser('create', help='Create a new task')
    create_parser.add_argument('title', help='Task title')
    create_parser.add_argument('description', help='Task description')
    create_parser.add_argument('--priority', choices=['low', 'medium', 'high', 'urgent'],
                              default='medium', help='Task priority')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List tasks')
    list_parser.add_argument('--status', choices=['pending', 'planning', 'executing', 
                                                  'completed', 'failed', 'cancelled'],
                            help='Filter by status')
    list_parser.add_argument('--limit', type=int, default=10, help='Maximum number of tasks')
    
    # Show command
    show_parser = subparsers.add_parser('show', help='Show task details')
    show_parser.add_argument('task_id', help='Task ID')
    
    # Queue command
    queue_parser = subparsers.add_parser('queue', help='Show queue status')
    
    # Health command
    health_parser = subparsers.add_parser('health', help='Perform health check')
    
    # Interactive command
    interactive_parser = subparsers.add_parser('interactive', help='Enter interactive mode')
    
    args = parser.parse_args()
    
    # If no command specified, show help
    if not args.command:
        parser.print_help()
        return
    
    # Initialize CLI
    cli = AgentCLI()
    await cli.initialize()
    
    try:
        # Execute commands
        if args.command == 'run':
            await cli.run_task(args.description, args.context)
        
        elif args.command == 'create':
            await cli.create_task(args.title, args.description, args.priority)
        
        elif args.command == 'list':
            await cli.list_tasks(args.status, args.limit)
        
        elif args.command == 'show':
            await cli.show_task(args.task_id)
        
        elif args.command == 'queue':
            await cli.queue_status()
        
        elif args.command == 'health':
            await cli.health_check()
        
        elif args.command == 'interactive':
            await cli.interactive_mode()
    
    finally:
        await cli.cleanup()


if __name__ == "__main__":
    asyncio.run(main())