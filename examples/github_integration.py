"""
GitHub MCP Integration Examples for the No-Code Agent System
"""

import asyncio
import json
from pathlib import Path

# Add the project root to Python path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from src.core.agent_coordinator import AgentCoordinator
from config.settings import Settings


async def example_github_integration_setup():
    """Example: Setting up GitHub integration"""
    print("=== GitHub Integration Setup Example ===")
    
    # Initialize settings and coordinator
    settings = Settings("config/settings.yaml")
    
    # Check if GitHub integration is enabled in config
    github_config = settings.get('github', {})
    if not github_config.get('enabled', False):
        print("⚠️  GitHub integration is disabled in config/settings.yaml")
        print("   Set 'github.enabled: true' to enable it")
        return
    
    coordinator = AgentCoordinator(settings)
    
    try:
        # Start the coordinator (this will initialize GitHub integration)
        await coordinator.start()
        
        # Check GitHub integration status
        github_status = coordinator.get_github_integration()
        if github_status:
            print("✅ GitHub integration initialized successfully")
            status = github_status.get_github_status()
            print(f"   Available: {status['available']}")
            print(f"   GitHub Agent: {status['agent_status']['mcp_running']}")
        else:
            print("❌ GitHub integration not available")
            
    except Exception as e:
        print(f"❌ GitHub integration failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_create_repository():
    """Example: Creating a new repository via GitHub MCP"""
    print("\n=== Create Repository Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        # Get GitHub integration
        github_integration = coordinator.get_github_integration()
        if not github_integration:
            print("❌ GitHub integration not available")
            return
        
        # Create a new repository
        repo_name = "test-project-2025"
        description = "A test project created via No-Code Agent System with GitHub MCP"
        
        result = await github_integration.create_project_repository(
            project_name=repo_name,
            description=description,
            private=False
        )
        
        if result['status'] == 'success':
            print(f"✅ Repository created: {repo_name}")
            print(f"   Repository URL: https://github.com/{result.get('owner', 'your-username')}/{repo_name}")
        else:
            print(f"❌ Failed to create repository: {result}")
            
    except Exception as e:
        print(f"❌ Repository creation failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_manage_issues():
    """Example: Managing GitHub issues"""
    print("\n=== GitHub Issues Management Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        github_integration = coordinator.get_github_integration()
        if not github_integration:
            print("❌ GitHub integration not available")
            return
        
        # Create an issue template
        repo_name = "test-project-2025"  # Use existing repo or change to your repo
        
        # Create a bug report issue
        bug_issue = await github_integration.github_agent.process({
            'action': 'create_issue',
            'repository': repo_name,
            'title': 'Bug: Example issue created via MCP',
            'body': '''## Bug Description
This is an example bug report created through the No-Code Agent System.

### Steps to Reproduce
1. Do something
2. Observe the issue

### Expected Behavior
Expected behavior description here.

### Actual Behavior
Actual behavior description here.''',
            'labels': ['bug', 'example']
        })
        
        if bug_issue['status'] == 'success':
            print("✅ Bug issue created successfully")
        
        # List recent issues
        issues_list = await github_integration.github_agent.process({
            'action': 'list_issues',
            'repository': repo_name,
            'state': 'open',
            'per_page': 5
        })
        
        if issues_list['status'] == 'success':
            print(f"✅ Found {issues_list['count']} open issues")
            for issue in issues_list.get('issues', []):
                print(f"   - {issue.get('title', 'No title')}")
        
    except Exception as e:
        print(f"❌ Issue management failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_setup_project_workflow():
    """Example: Setting up GitHub Actions workflow"""
    print("\n=== GitHub Actions Workflow Setup Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        github_integration = coordinator.get_github_integration()
        if not github_integration:
            print("❌ GitHub integration not available")
            return
        
        repo_name = "test-project-2025"
        
        # Setup Python CI workflow
        workflow_result = await github_integration.setup_project_workflow(
            repo_name=repo_name,
            workflow_type="python"
        )
        
        if workflow_result['status'] == 'success':
            print("✅ GitHub Actions workflow created successfully")
            print("   Workflow file: .github/workflows/python.yml")
            print("   The workflow will run on push and pull requests")
        else:
            print(f"❌ Workflow setup failed: {workflow_result}")
        
    except Exception as e:
        print(f"❌ Workflow setup failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_repository_analytics():
    """Example: Getting repository analytics"""
    print("\n=== Repository Analytics Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        github_integration = coordinator.get_github_integration()
        if not github_integration:
            print("❌ GitHub integration not available")
            return
        
        repo_name = "test-project-2025"
        
        # Get repository analytics
        analytics = await github_integration.get_repository_analytics(repo_name)
        
        if 'analytics_summary' in analytics:
            summary = analytics['analytics_summary']
            print("✅ Repository Analytics:")
            print(f"   Total Issues: {summary.get('total_issues', 0)}")
            print(f"   Recent Activity: {summary.get('recent_activity', 0)}")
            print(f"   PR Activity: {summary.get('pr_activity', 0)}")
        else:
            print("❌ Failed to get analytics")
        
    except Exception as e:
        print(f"❌ Analytics failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_create_pull_request():
    """Example: Creating a pull request"""
    print("\n=== Pull Request Creation Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        github_integration = coordinator.get_github_integration()
        if not github_integration:
            print("❌ GitHub integration not available")
            return
        
        repo_name = "test-project-2025"
        
        # Create a pull request
        pr_result = await github_integration.github_agent.process({
            'action': 'create_pull_request',
            'repository': repo_name,
            'title': 'Feature: Add new functionality via MCP',
            'body': '''## Pull Request Description
This PR adds new functionality created through the No-Code Agent System.

### Changes Made
- Added new feature
- Improved existing functionality
- Updated documentation

### Testing
- [ ] Tests pass locally
- [ ] Integration tests pass
- [ ] Manual testing completed

### Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated''',
            'head': 'feature-branch',  # Your branch name
            'base': 'main'
        })
        
        if pr_result['status'] == 'success':
            print("✅ Pull request created successfully")
            print(f"   PR Title: {pr_result.get('pr_title', 'No title')}")
        else:
            print(f"❌ PR creation failed: {pr_result}")
        
    except Exception as e:
        print(f"❌ Pull request creation failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def example_end_to_end_github_workflow():
    """Example: Complete GitHub workflow from project creation to deployment"""
    print("\n=== End-to-End GitHub Workflow Example ===")
    
    settings = Settings("config/settings.yaml")
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        github_integration = coordinator.get_github_integration()
        if not github_integration:
            print("❌ GitHub integration not available")
            return
        
        # Step 1: Create a new project repository
        project_name = "no-code-agent-project"
        description = "Complete project created via No-Code Agent System"
        
        print("🚀 Step 1: Creating repository...")
        repo_result = await github_integration.create_project_repository(
            project_name=project_name,
            description=description,
            private=False
        )
        
        if repo_result['status'] != 'success':
            print(f"❌ Repository creation failed: {repo_result}")
            return
        
        print(f"✅ Repository created: {project_name}")
        
        # Step 2: Setup project workflow
        print("🔧 Step 2: Setting up GitHub Actions workflow...")
        workflow_result = await github_integration.setup_project_workflow(
            repo_name=project_name,
            workflow_type="python"
        )
        
        if workflow_result['status'] == 'success':
            print("✅ GitHub Actions workflow setup complete")
        
        # Step 3: Create initial issues
        print("📋 Step 3: Creating initial project issues...")
        
        initial_issues = [
            {
                'title': 'Setup: Configure project dependencies',
                'body': 'Set up project dependencies and development environment.',
                'labels': ['setup', 'enhancement']
            },
            {
                'title': 'Documentation: Write project README',
                'body': 'Create comprehensive README with setup and usage instructions.',
                'labels': ['documentation']
            },
            {
                'title': 'Testing: Implement test suite',
                'body': 'Create comprehensive test coverage for the project.',
                'labels': ['testing', 'enhancement']
            }
        ]
        
        for issue in initial_issues:
            issue_result = await github_integration.github_agent.process({
                'action': 'create_issue',
                'repository': project_name,
                **issue
            })
            
            if issue_result['status'] == 'success':
                print(f"✅ Created issue: {issue['title']}")
        
        # Step 4: Create project milestones
        print("🎯 Step 4: Creating project milestones...")
        
        milestones = [
            {
                'title': 'v1.0.0 - Initial Release',
                'description': 'First stable release with core functionality',
                'due_date': '2025-03-01T00:00:00Z'
            },
            {
                'title': 'v1.1.0 - Enhancement Release',
                'description': 'Additional features and improvements',
                'due_date': '2025-06-01T00:00:00Z'
            }
        ]
        
        for milestone in milestones:
            milestone_result = await github_integration.github_agent.process({
                'action': 'create_milestone',
                'repository': project_name,
                **milestone
            })
            
            if milestone_result['status'] == 'success':
                print(f"✅ Created milestone: {milestone['title']}")
        
        # Step 5: Get project analytics
        print("📊 Step 5: Generating project analytics...")
        analytics = await github_integration.get_repository_analytics(project_name)
        
        if 'analytics_summary' in analytics:
            summary = analytics['analytics_summary']
            print("✅ Project Analytics:")
            print(f"   Repository: {project_name}")
            print(f"   Total Issues Created: {len(initial_issues)}")
            print(f"   Milestones Created: {len(milestones)}")
            print(f"   Workflow Setup: ✅")
        
        print("\n🎉 Complete GitHub project workflow finished successfully!")
        print(f"   Repository: https://github.com/{github_integration.github_agent.owner}/{project_name}")
        
    except Exception as e:
        print(f"❌ End-to-end workflow failed: {e}")
    
    finally:
        await coordinator.shutdown()


async def main():
    """Run all GitHub integration examples"""
    print("No-Code Agent System - GitHub MCP Integration Examples")
    print("=" * 60)
    
    # Check configuration
    config_path = Path("config/settings.yaml")
    if not config_path.exists():
        print("❌ Configuration file not found")
        return
    
    # Check if GitHub is enabled
    settings = Settings("config/settings.yaml")
    github_config = settings.get('github', {})
    
    if not github_config.get('enabled', False):
        print("⚠️  GitHub integration is disabled")
        print("   To enable it, set 'github.enabled: true' in config/settings.yaml")
        print("   and add your GitHub token to 'github.mcp_server.token'")
        return
    
    # Check if GitHub token is configured
    github_token = github_config.get('mcp_server', {}).get('token', '')
    if not github_token or github_token == "your_github_token_here":
        print("⚠️  GitHub token not configured")
        print("   Add your GitHub token to 'github.mcp_server.token' in config/settings.yaml")
        return
    
    # Run examples
    print("Running GitHub MCP integration examples...\n")
    
    await example_github_integration_setup()
    await example_create_repository()
    await example_manage_issues()
    await example_setup_project_workflow()
    await example_repository_analytics()
    await example_create_pull_request()
    await example_end_to_end_github_workflow()
    
    print("\n🎯 All GitHub integration examples completed!")


if __name__ == "__main__":
    asyncio.run(main())