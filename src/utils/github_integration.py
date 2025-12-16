"""
GitHub integration utilities for the No-Code Agent System
"""

import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

from .github_mcp_agent import GitHubMCPAgent


class GitHubIntegration:
    """High-level GitHub integration utilities"""
    
    def __init__(self, coordinator):
        self.coordinator = coordinator
        self.logger = logging.getLogger(__name__)
        self.github_agent = None
    
    async def initialize(self, config: Dict[str, Any]):
        """Initialize GitHub integration"""
        github_config = config.get('github', {})
        
        if not github_config.get('enabled', False):
            self.logger.info("GitHub integration disabled")
            return
        
        # Create GitHub MCP agent
        self.github_agent = GitHubMCPAgent(github_config, self.coordinator.settings)
        
        # Add to coordinator
        self.coordinator.agents['github'] = self.github_agent
        
        # Initialize the agent
        await self.github_agent.start()
        
        self.logger.info("GitHub integration initialized")
    
    async def create_project_repository(self, project_name: str, description: str = "", 
                                      private: bool = False) -> Dict[str, Any]:
        """Create a complete project repository"""
        if not self.github_agent:
            raise RuntimeError("GitHub integration not initialized")
        
        # Create repository
        result = await self.github_agent.process({
            'action': 'create_repository',
            'name': project_name,
            'description': description,
            'private': private,
            'auto_init': True
        })
        
        if result['status'] == 'success':
            self.logger.info(f"Created repository: {project_name}")
            
            # Create initial project structure
            await self._create_project_structure(project_name, description)
        
        return result
    
    async def _create_project_structure(self, repo_name: str, description: str):
        """Create initial project structure"""
        # Create README
        readme_content = f"""# {repo_name}

{description}

## Setup

```bash
pip install -r requirements.txt
python main.py
```

## Usage

See the documentation for usage instructions.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License
"""
        
        # Commit README
        await self.github_agent.process({
            'action': 'commit_changes',
            'message': f"Initial commit: Add README for {repo_name}",
            'files': [
                {
                    'path': 'README.md',
                    'content': readme_content
                }
            ]
        })
    
    async def create_issue_template(self, repo_name: str, issue_types: List[str] = None) -> Dict[str, Any]:
        """Create issue templates for the repository"""
        if not issue_types:
            issue_types = ['bug', 'feature', 'documentation']
        
        templates = {}
        
        for issue_type in issue_types:
            if issue_type == 'bug':
                templates[f'.github/ISSUE_TEMPLATE/bug_report.md'] = """---
name: Bug report
about: Create a report to help us improve
title: '[BUG] '
labels: bug
assignees: ''

---

**Describe the bug**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected behavior**
A clear and concise description of what you expected to happen.

**Screenshots**
If applicable, add screenshots to help explain your problem.

**Environment:**
 - OS: [e.g. iOS]
 - Browser [e.g. chrome, safari]
 - Version [e.g. 22]

**Additional context**
Add any other context about the problem here.
"""
            
            elif issue_type == 'feature':
                templates[f'.github/ISSUE_TEMPLATE/feature_request.md'] = """---
name: Feature request
about: Suggest an idea for this project
title: '[FEATURE] '
labels: enhancement
assignees: ''

---

**Is your feature request related to a problem? Please describe.**
A clear and concise description of what the problem is. Ex. I'm always frustrated when [...]

**Describe the solution you'd like**
A clear and concise description of what you want to happen.

**Describe alternatives you've considered**
A clear and concise description of any alternative solutions or features you've considered.

**Additional context**
Add any other context or screenshots about the feature request here.
"""
        
        # Commit templates
        result = await self.github_agent.process({
            'action': 'commit_changes',
            'message': "Add issue templates",
            'files': [
                {
                    'path': path,
                    'content': content
                } for path, content in templates.items()
            ]
        })
        
        return result
    
    async def setup_project_workflow(self, repo_name: str, workflow_type: str = "python") -> Dict[str, Any]:
        """Setup GitHub Actions workflow for the project"""
        workflows = {}
        
        if workflow_type == "python":
            workflows['.github/workflows/python.yml'] = """name: Python CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.8, 3.9, '3.10', '3.11']

    steps:
    - uses: actions/checkout@v3
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v3
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install -r requirements-dev.txt
    - name: Lint with flake8
      run: |
        flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
        flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
    - name: Test with pytest
      run: |
        pytest
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
"""
        
        elif workflow_type == "node":
            workflows['.github/workflows/node.yml'] = """name: Node.js CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3
    - name: Use Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
        cache: 'npm'
    - name: Install dependencies
      run: npm ci
    - name: Run tests
      run: npm test
    - name: Build
      run: npm run build --if-present
"""
        
        # Commit workflows
        result = await self.github_agent.process({
            'action': 'commit_changes',
            'message': f"Add {workflow_type} CI workflow",
            'files': [
                {
                    'path': path,
                    'content': content
                } for path, content in workflows.items()
            ]
        })
        
        return result
    
    async def create_project_from_template(self, template_repo: str, new_repo_name: str,
                                         description: str = "", private: bool = False) -> Dict[str, Any]:
        """Create a new repository from a template"""
        if not self.github_agent:
            raise RuntimeError("GitHub integration not initialized")
        
        # Create repository from template
        result = await self.github_agent.process({
            'action': 'create_repository_from_template',
            'template_owner': self.github_agent.owner,
            'template_repo': template_repo,
            'name': new_repo_name,
            'description': description,
            'private': private
        })
        
        return result
    
    async def manage_project_issues(self, repo_name: str, project_management: Dict[str, Any]) -> Dict[str, Any]:
        """Manage project issues and milestones"""
        results = {}
        
        # Create milestones
        if 'milestones' in project_management:
            for milestone in project_management['milestones']:
                result = await self.github_agent.process({
                    'action': 'create_milestone',
                    'repository': repo_name,
                    'title': milestone['title'],
                    'description': milestone.get('description', ''),
                    'due_on': milestone.get('due_date', '')
                })
                results[f"milestone_{milestone['title']}"] = result
        
        # Create project board
        if 'project_board' in project_management:
            board_config = project_management['project_board']
            result = await self.github_agent.process({
                'action': 'create_project',
                'repository': repo_name,
                'name': board_config['name'],
                'body': board_config.get('description', '')
            })
            results['project_board'] = result
        
        return results
    
    async def sync_local_repository(self, repo_name: str, local_path: str) -> Dict[str, Any]:
        """Sync local repository with GitHub"""
        if not self.github_agent:
            raise RuntimeError("GitHub integration not initialized")
        
        result = await self.github_agent.process({
            'action': 'sync_repository',
            'repository': repo_name,
            'local_path': local_path
        })
        
        return result
    
    async def get_repository_analytics(self, repo_name: str) -> Dict[str, Any]:
        """Get repository analytics and statistics"""
        if not self.github_agent:
            raise RuntimeError("GitHub integration not initialized")
        
        # Get repository info
        repo_info = await self.github_agent.process({
            'action': 'get_repository_info',
            'repository': repo_name
        })
        
        # Get recent issues
        recent_issues = await self.github_agent.process({
            'action': 'list_issues',
            'repository': repo_name,
            'state': 'all',
            'per_page': 10
        })
        
        # Get recent pull requests
        recent_prs = await self.github_agent.process({
            'action': 'list_pull_requests',
            'repository': repo_name,
            'state': 'all',
            'per_page': 10
        })
        
        return {
            'repository_info': repo_info,
            'recent_issues': recent_issues,
            'recent_pull_requests': recent_prs,
            'analytics_summary': {
                'total_issues': repo_info.get('result', {}).get('open_issues_count', 0),
                'recent_activity': len(recent_issues.get('issues', [])),
                'pr_activity': len(recent_prs.get('pull_requests', []))
            }
        }
    
    async def create_release(self, repo_name: str, version: str, notes: str) -> Dict[str, Any]:
        """Create a new release"""
        if not self.github_agent:
            raise RuntimeError("GitHub integration not initialized")
        
        result = await self.github_agent.process({
            'action': 'create_release',
            'repository': repo_name,
            'tag_name': version,
            'name': f"Release {version}",
            'body': notes,
            'draft': False,
            'prerelease': False
        })
        
        return result
    
    def get_github_status(self) -> Dict[str, Any]:
        """Get GitHub integration status"""
        if not self.github_agent:
            return {
                'initialized': False,
                'available': False
            }
        
        return {
            'initialized': True,
            'available': True,
            'agent_status': self.github_agent.get_github_status()
        }