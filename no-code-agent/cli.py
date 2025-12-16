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
                
                elif command == 'github-status':
                    await self.github_status()
                
                elif command.startswith('github-create-repo '):
                    repo_name = command[18:].strip()
                    if repo_name:
                        await self.github_create_repository(repo_name)
                    else:
                        print("Please provide repository name")
                
                elif command.startswith('github-create-issue '):
                    issue_parts = command[20:].split(' ', 1)
                    if len(issue_parts) == 2:
                        await self.github_create_issue(issue_parts[0], issue_parts[1])
                    else:
                        print("Usage: github-create-issue <title> <description>")
                
                elif command == 'github-list-issues':
                    await self.github_list_issues()
                
                elif command == 'github-setup-workflow':
                    await self.github_setup_workflow()
                
                elif command == 'github-analytics':
                    await self.github_analytics()
                
                elif command == 'browser-status':
                    await self.browser_status()
                
                elif command.startswith('browser-navigate '):
                    url = command[17:].strip()
                    if url:
                        await self.browser_navigate(url)
                    else:
                        print("Please provide a URL")
                
                elif command == 'browser-analysis':
                    await self.browser_comprehensive_analysis()
                
                elif command == 'browser-mobile-test':
                    await self.browser_mobile_testing()
                
                elif command == 'browser-accessibility':
                    await self.browser_accessibility_check()
                
                elif command == 'mobile-optimize':
                    await self.mobile_optimization_status()
                
                else:
                    print(f"Unknown command: {command}")
                    print("Type 'help' for available commands")
            
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
    
    async def github_status(self):
        """Check GitHub integration status"""
        try:
            github_integration = self.coordinator.get_github_integration()
            if github_integration:
                status = github_integration.get_github_status()
                print("🔗 GitHub Integration Status:")
                print(f"  Available: {'✅' if status['available'] else '❌'}")
                print(f"  Initialized: {'✅' if status['initialized'] else '❌'}")
                if status['initialized']:
                    agent_status = status['agent_status']
                    print(f"  MCP Running: {'✅' if agent_status['mcp_running'] else '❌'}")
                    print(f"  GitHub Token: {'✅' if agent_status['github_token_configured'] else '❌'}")
            else:
                print("❌ GitHub integration not available")
        except Exception as e:
            print(f"❌ GitHub status check failed: {e}")
    
    async def github_create_repository(self, repo_name: str):
        """Create a new GitHub repository"""
        try:
            github_integration = self.coordinator.get_github_integration()
            if not github_integration:
                print("❌ GitHub integration not available")
                return
            
            description = input("Repository description (optional): ").strip()
            private = input("Make private? (y/N): ").lower() == 'y'
            
            result = await github_integration.create_project_repository(
                project_name=repo_name,
                description=description or f"Repository created via No-Code Agent System",
                private=private
            )
            
            if result['status'] == 'success':
                print(f"✅ Repository '{repo_name}' created successfully")
            else:
                print(f"❌ Failed to create repository: {result}")
                
        except Exception as e:
            print(f"❌ Repository creation failed: {e}")
    
    async def github_create_issue(self, title: str, description: str):
        """Create a GitHub issue"""
        try:
            github_integration = self.coordinator.get_github_integration()
            if not github_integration:
                print("❌ GitHub integration not available")
                return
            
            repo_name = input("Repository name (default: test-project-2025): ").strip() or "test-project-2025"
            labels_input = input("Labels (comma-separated, optional): ").strip()
            labels = [label.strip() for label in labels_input.split(',')] if labels_input else []
            
            result = await github_integration.github_agent.process({
                'action': 'create_issue',
                'repository': repo_name,
                'title': title,
                'body': description,
                'labels': labels
            })
            
            if result['status'] == 'success':
                print(f"✅ Issue '{title}' created successfully")
            else:
                print(f"❌ Failed to create issue: {result}")
                
        except Exception as e:
            print(f"❌ Issue creation failed: {e}")
    
    async def github_list_issues(self):
        """List GitHub issues"""
        try:
            github_integration = self.coordinator.get_github_integration()
            if not github_integration:
                print("❌ GitHub integration not available")
                return
            
            repo_name = input("Repository name (default: test-project-2025): ").strip() or "test-project-2025"
            state = input("Issue state (open/closed/all, default: open): ").strip() or "open"
            
            result = await github_integration.github_agent.process({
                'action': 'list_issues',
                'repository': repo_name,
                'state': state,
                'per_page': 10
            })
            
            if result['status'] == 'success':
                issues = result.get('issues', [])
                print(f"📋 {len(issues)} {state} issues found:")
                for issue in issues[:5]:  # Show first 5
                    print(f"  - {issue.get('title', 'No title')} (#{issue.get('number', '?')})")
            else:
                print(f"❌ Failed to list issues: {result}")
                
        except Exception as e:
            print(f"❌ Issue listing failed: {e}")
    
    async def github_setup_workflow(self):
        """Setup GitHub Actions workflow"""
        try:
            github_integration = self.coordinator.get_github_integration()
            if not github_integration:
                print("❌ GitHub integration not available")
                return
            
            repo_name = input("Repository name (default: test-project-2025): ").strip() or "test-project-2025"
            workflow_type = input("Workflow type (python/node, default: python): ").strip() or "python"
            
            result = await github_integration.setup_project_workflow(
                repo_name=repo_name,
                workflow_type=workflow_type
            )
            
            if result['status'] == 'success':
                print(f"✅ GitHub Actions workflow created for {workflow_type}")
            else:
                print(f"❌ Workflow setup failed: {result}")
                
        except Exception as e:
            print(f"❌ Workflow setup failed: {e}")
    
    async def github_analytics(self):
        """Show GitHub repository analytics"""
        try:
            github_integration = self.coordinator.get_github_integration()
            if not github_integration:
                print("❌ GitHub integration not available")
                return
            
            repo_name = input("Repository name (default: test-project-2025): ").strip() or "test-project-2025"
            
            analytics = await github_integration.get_repository_analytics(repo_name)
            
            if 'analytics_summary' in analytics:
                summary = analytics['analytics_summary']
                print("📊 Repository Analytics:")
                print(f"  Repository: {repo_name}")
                print(f"  Total Issues: {summary.get('total_issues', 0)}")
                print(f"  Recent Activity: {summary.get('recent_activity', 0)}")
                print(f"  PR Activity: {summary.get('pr_activity', 0)}")
            else:
                print("❌ Failed to get analytics")
                
        except Exception as e:
            print(f"❌ Analytics failed: {e}")
    
    async def browser_status(self):
        """Check browser automation status"""
        try:
            browser_agent = self.coordinator.agents.get('browser')
            if browser_agent:
                status = browser_agent.get_browser_automation_status()
                print("🌐 Browser Automation Status:")
                print(f"  Available: {'✅' if status.get('available_agents', 0) > 0 else '❌'}")
                print(f"  Mobile optimized: {'✅' if status.get('mobile_optimized') else '❌'}")
                print(f"  Termux mode: {'✅' if status.get('termux_mode') else '❌'}")
                
                chrome_status = status.get('chrome_devtools', {})
                if chrome_status.get('available'):
                    print(f"  Chrome DevTools: {'✅' if chrome_status.get('mcp_running') else '❌'}")
                else:
                    print(f"  Chrome DevTools: ❌ Not available")
                
                playwright_status = status.get('playwright', {})
                if playwright_status.get('available'):
                    print(f"  Playwright: {'✅' if playwright_status.get('mcp_running') else '❌'}")
                else:
                    print(f"  Playwright: ❌ Not available")
                
                print(f"  Total capabilities: {status.get('total_capabilities', 0)}")
                print(f"  Performance history: {status.get('performance_history_count', 0)}")
            else:
                print("❌ Browser automation agent not available")
        except Exception as e:
            print(f"❌ Browser status check failed: {e}")
    
    async def browser_navigate(self, url: str):
        """Navigate to a URL using browser automation"""
        try:
            browser_agent = self.coordinator.agents.get('browser')
            if not browser_agent:
                print("❌ Browser automation agent not available")
                return
            
            result = await browser_agent.process({
                'action': 'navigate',
                'url': url,
                'preferred_agent': 'auto'
            })
            
            if result['status'] == 'success':
                print(f"✅ Navigated to {url}")
                print(f"   Title: {result.get('title', 'N/A')}")
                print(f"   Final URL: {result.get('final_url', 'N/A')}")
            else:
                print(f"❌ Navigation failed: {result}")
                
        except Exception as e:
            print(f"❌ Browser navigation failed: {e}")
    
    async def browser_comprehensive_analysis(self):
        """Perform comprehensive web analysis"""
        try:
            browser_agent = self.coordinator.agents.get('browser')
            if not browser_agent:
                print("❌ Browser automation agent not available")
                return
            
            url = input("Enter URL to analyze (default: https://example.com): ").strip() or "https://example.com"
            
            print(f"🔍 Performing comprehensive analysis of {url}...")
            result = await browser_agent.comprehensive_web_analysis(url, "full")
            
            if result['status'] == 'success':
                report = result.get('comprehensive_report', {})
                print("✅ Analysis completed!")
                print(f"   Performance score: {report.get('performance_score', 0):.1f}/100")
                print(f"   Accessibility score: {report.get('accessibility_score', 0):.1f}/100")
                print(f"   Overall score: {report.get('overall_score', 0):.1f}/100")
                
                issues = report.get('issues_found', [])
                if issues:
                    print(f"   Issues found: {len(issues)}")
                    for issue in issues[:3]:
                        print(f"     - {issue}")
                
                recommendations = report.get('recommendations', [])
                if recommendations:
                    print(f"   Recommendations: {len(recommendations)}")
                    for rec in recommendations[:3]:
                        print(f"     - {rec}")
            else:
                print(f"❌ Analysis failed: {result}")
                
        except Exception as e:
            print(f"❌ Comprehensive analysis failed: {e}")
    
    async def browser_mobile_testing(self):
        """Perform mobile browser testing"""
        try:
            browser_agent = self.coordinator.agents.get('browser')
            if not browser_agent:
                print("❌ Browser automation agent not available")
                return
            
            url = input("Enter URL to test (default: https://example.com): ").strip() or "https://example.com"
            device = input("Enter device type (iPhone/Android/iPad, default: iPhone): ").strip() or "iPhone"
            
            print(f"📱 Testing {url} on {device}...")
            result = await browser_agent.mobile_browser_testing(url, device)
            
            if result['status'] == 'success':
                mobile_report = result.get('mobile_report', {})
                print("✅ Mobile testing completed!")
                print(f"   Responsive design score: {mobile_report.get('responsive_design_score', 0):.1f}/100")
                print(f"   Touch friendliness score: {mobile_report.get('touch_friendliness_score', 0):.1f}/100")
                print(f"   Mobile performance: {mobile_report.get('performance_on_mobile', 0):.1f}/100")
                
                mobile_issues = mobile_report.get('mobile_issues', [])
                if mobile_issues:
                    print(f"   Mobile issues found: {len(mobile_issues)}")
                    for issue in mobile_issues[:3]:
                        print(f"     - {issue}")
            else:
                print(f"❌ Mobile testing failed: {result}")
                
        except Exception as e:
            print(f"❌ Mobile testing failed: {e}")
    
    async def browser_accessibility_check(self):
        """Check website accessibility"""
        try:
            browser_agent = self.coordinator.agents.get('browser')
            if not browser_agent:
                print("❌ Browser automation agent not available")
                return
            
            url = input("Enter URL to check (default: https://example.com): ").strip() or "https://example.com"
            
            print(f"♿ Checking accessibility of {url}...")
            result = await browser_agent.process({
                'action': 'get_accessibility_tree',
                'url': url,
                'preferred_agent': 'playwright'
            })
            
            if result['status'] == 'success':
                print("✅ Accessibility check completed!")
                a11y_info = result.get('accessibility_info', {})
                print(f"   Accessibility score: {a11y_info.get('accessibility_score', 0)}/100")
                print(f"   Element count: {result.get('element_count', 0)}")
                print(f"   Navigation elements: {len(result.get('navigation_elements', []))}")
                
                a11y_issues = a11y_info.get('issues_found', [])
                if a11y_issues:
                    print(f"   Accessibility issues: {len(a11y_issues)}")
                    for issue in a11y_issues[:3]:
                        print(f"     - {issue}")
                
                missing_alt = a11y_info.get('missing_alt_text', 0)
                if missing_alt > 0:
                    print(f"   Images without alt text: {missing_alt}")
            else:
                print(f"❌ Accessibility check failed: {result}")
                
        except Exception as e:
            print(f"❌ Accessibility check failed: {e}")
    
    async def mobile_optimization_status(self):
        """Show mobile optimization status"""
        try:
            from src.utils.mobile_optimization import MobileOptimizer
            
            optimizer = MobileOptimizer()
            device_info = optimizer.device_info
            resource_limits = optimizer.get_resource_limits()
            
            print("📱 Mobile Optimization Status:")
            print(f"   Termux detected: {'✅' if device_info.get('is_termux') else '❌'}")
            print(f"   Android detected: {'✅' if device_info.get('is_android') else '❌'}")
            
            memory = device_info.get('memory', {})
            if memory:
                print(f"   Total memory: {memory.get('total_gb', 0):.1f}GB")
                print(f"   Memory usage: {memory.get('percent', 0):.1f}%")
            
            cpu = device_info.get('cpu', {})
            if cpu:
                print(f"   CPU cores: {cpu.get('count', 'Unknown')}")
                print(f"   CPU usage: {cpu.get('usage_percent', 0):.1f}%")
            
            print(f"\n⚙️  Resource Limits:")
            print(f"   Max memory: {resource_limits.get('max_memory_mb', 'N/A')} MB")
            print(f"   Max CPU %: {resource_limits.get('max_cpu_percent', 'N/A')}%")
            print(f"   Concurrent sessions: {resource_limits.get('concurrent_sessions', 'N/A')}")
            print(f"   Browser cache: {resource_limits.get('browser_cache_size_mb', 'N/A')} MB")
            
            # Show resource monitoring
            resource_usage = optimizer.monitor_resource_usage()
            if 'error' not in resource_usage:
                print(f"\n📊 Current Usage:")
                memory = resource_usage.get('memory', {})
                print(f"   Memory: {memory.get('used_gb', 0):.1f}GB / {memory.get('total_gb', 0):.1f}GB")
                print(f"   CPU: {resource_usage.get('cpu_percent', 0):.1f}%")
            
        except Exception as e:
            print(f"❌ Mobile optimization status failed: {e}")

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
  
  GitHub Commands:
  github-status         - Check GitHub integration status
  github-create-repo <name> - Create new GitHub repository
  github-create-issue <title> <desc> - Create GitHub issue
  github-list-issues    - List repository issues
  github-setup-workflow - Setup GitHub Actions workflow
  github-analytics      - Show repository analytics
  
  Browser Automation Commands:
  browser-status        - Check browser automation status
  browser-navigate <url> - Navigate to URL
  browser-analysis      - Comprehensive web analysis
  browser-mobile-test   - Mobile browser testing
  browser-accessibility - Accessibility check
  mobile-optimize       - Mobile optimization status
  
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
    
    # GitHub commands
    github_parser = subparsers.add_parser('github', help='GitHub integration commands')
    github_subparsers = github_parser.add_subparsers(dest='github_command', help='GitHub commands')
    
    # GitHub status command
    github_status_parser = github_subparsers.add_parser('status', help='Check GitHub integration status')
    
    # GitHub create repository command
    github_repo_parser = github_subparsers.add_parser('create-repo', help='Create a new repository')
    github_repo_parser.add_argument('name', help='Repository name')
    github_repo_parser.add_argument('--description', help='Repository description')
    github_repo_parser.add_argument('--private', action='store_true', help='Make repository private')
    
    # GitHub create issue command
    github_issue_parser = github_subparsers.add_parser('create-issue', help='Create a GitHub issue')
    github_issue_parser.add_argument('title', help='Issue title')
    github_issue_parser.add_argument('description', help='Issue description')
    github_issue_parser.add_argument('--repository', help='Repository name')
    github_issue_parser.add_argument('--labels', help='Comma-separated labels')
    
    # GitHub list issues command
    github_list_parser = github_subparsers.add_parser('list-issues', help='List repository issues')
    github_list_parser.add_argument('--repository', help='Repository name')
    github_list_parser.add_argument('--state', choices=['open', 'closed', 'all'], default='open', help='Issue state')
    
    # GitHub setup workflow command
    github_workflow_parser = github_subparsers.add_parser('setup-workflow', help='Setup GitHub Actions workflow')
    github_workflow_parser.add_argument('--repository', help='Repository name')
    github_workflow_parser.add_argument('--type', choices=['python', 'node'], default='python', help='Workflow type')
    
    # GitHub analytics command
    github_analytics_parser = github_subparsers.add_parser('analytics', help='Show repository analytics')
    github_analytics_parser.add_argument('repository', help='Repository name')
    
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
        
        elif args.command == 'github':
            if args.github_command == 'status':
                await cli.github_status()
            elif args.github_command == 'create-repo':
                await cli.github_create_repository(args.name)
            elif args.github_command == 'create-issue':
                labels = args.labels.split(',') if args.labels else []
                # For now, we'll use the basic issue creation without passing labels
                await cli.github_create_issue(args.title, args.description)
            elif args.github_command == 'list-issues':
                await cli.github_list_issues()
            elif args.github_command == 'setup-workflow':
                await cli.github_setup_workflow()
            elif args.github_command == 'analytics':
                await cli.github_analytics()
            else:
                github_parser.print_help()
    
    finally:
        await cli.cleanup()


if __name__ == "__main__":
    asyncio.run(main())