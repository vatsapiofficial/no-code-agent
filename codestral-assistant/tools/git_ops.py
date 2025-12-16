"""
Git operations tool for Codestral Assistant.
"""

import subprocess
import json
from typing import List, Dict, Optional, Any
import asyncio
import os
from pathlib import Path

from codestral_assistantcore.assistant import CodestralAssistant


class GitOperationsTool:
    """Tool for Git operations and repository management."""
    
    def __init__(self, assistant: CodestralAssistant):
        self.assistant = assistant
    
    async def run_git_command(self, command: List[str], cwd: str = ".") -> Dict[str, Any]:
        """Run git command and return result."""
        try:
            process = await asyncio.create_subprocess_exec(
                'git', *command,
                cwd=cwd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            return {
                'success': process.returncode == 0,
                'returncode': process.returncode,
                'stdout': stdout.decode('utf-8').strip(),
                'stderr': stderr.decode('utf-8').strip()
            }
            
        except FileNotFoundError:
            return {
                'success': False,
                'returncode': -1,
                'stdout': '',
                'stderr': 'Git not found. Please install git.'
            }
        except Exception as e:
            return {
                'success': False,
                'returncode': -1,
                'stdout': '',
                'stderr': str(e)
            }
    
    async def is_git_repository(self, path: str = ".") -> bool:
        """Check if directory is a git repository."""
        result = await self.run_git_command(['rev-parse', '--git-dir'], cwd=path)
        return result['success']
    
    async def init_repository(self, path: str = ".", bare: bool = False) -> str:
        """Initialize a new git repository."""
        command = ['init']
        if bare:
            command.append('--bare')
        
        result = await self.run_git_command(command, cwd=path)
        
        if result['success']:
            return f"✅ Git repository initialized at {path}"
        else:
            raise Exception(f"Failed to initialize git repository: {result['stderr']}")
    
    async def get_repository_status(self, path: str = ".") -> Dict[str, Any]:
        """Get git repository status."""
        if not await self.is_git_repository(path):
            return {'error': 'Not a git repository'}
        
        # Get status
        status_result = await self.run_git_command(['status', '--porcelain'], cwd=path)
        
        # Get current branch
        branch_result = await self.run_git_command(['rev-parse', '--abbrev-ref', 'HEAD'], cwd=path)
        
        # Get last commit
        last_commit_result = await self.run_git_command(['log', '-1', '--oneline'], cwd=path)
        
        # Get remote status
        remote_result = await self.run_git_command(['remote', '-v'], cwd=path)
        
        return {
            'is_repository': True,
            'current_branch': branch_result['stdout'] if branch_result['success'] else 'unknown',
            'last_commit': last_commit_result['stdout'] if last_commit_result['success'] else 'No commits',
            'has_remote': remote_result['success'] and bool(remote_result['stdout']),
            'remote_url': remote_result['stdout'].split('\n')[0].split('\t')[1] if remote_result['success'] and remote_result['stdout'] else None,
            'modified_files': status_result['stdout'].split('\n') if status_result['success'] and status_result['stdout'] else [],
            'has_changes': bool(status_result['stdout']) if status_result['success'] else False
        }
    
    async def get_file_diff(self, file_path: str = None, cached: bool = False) -> str:
        """Get diff for files."""
        command = ['diff']
        if cached:
            command.append('--cached')
        if file_path:
            command.append(file_path)
        
        result = await self.run_git_command(command)
        
        if result['success']:
            return result['stdout'] or "No changes to show."
        else:
            raise Exception(f"Failed to get diff: {result['stderr']}")
    
    async def stage_files(self, files: List[str] = None) -> str:
        """Stage files for commit."""
        command = ['add']
        if files:
            command.extend(files)
        else:
            command.append('.')  # Stage all changes
        
        result = await self.run_git_command(command)
        
        if result['success']:
            return "✅ Files staged for commit"
        else:
            raise Exception(f"Failed to stage files: {result['stderr']}")
    
    async def commit_changes(self, message: str) -> str:
        """Commit staged changes."""
        if not message:
            raise Exception("Commit message is required")
        
        result = await self.run_git_command(['commit', '-m', message])
        
        if result['success']:
            return f"✅ Changes committed: {message}"
        else:
            raise Exception(f"Failed to commit: {result['stderr']}")
    
    async def create_branch(self, branch_name: str, checkout: bool = True) -> str:
        """Create a new branch."""
        command = ['checkout', '-b', branch_name] if checkout else ['branch', branch_name]
        
        result = await self.run_git_command(command)
        
        if result['success']:
            action = "Switched to" if checkout else "Created"
            return f"✅ {action} new branch: {branch_name}"
        else:
            raise Exception(f"Failed to create branch: {result['stderr']}")
    
    async def switch_branch(self, branch_name: str) -> str:
        """Switch to existing branch."""
        result = await self.run_git_command(['checkout', branch_name])
        
        if result['success']:
            return f"✅ Switched to branch: {branch_name}"
        else:
            raise Exception(f"Failed to switch branch: {result['stderr']}")
    
    async def list_branches(self) -> List[Dict[str, str]]:
        """List all branches."""
        result = await self.run_git_command(['branch', '-a'])
        
        if result['success']:
            branches = []
            for line in result['stdout'].split('\n'):
                line = line.strip()
                if line:
                    current = line.startswith('*')
                    name = line[1:].strip() if current else line
                    branches.append({
                        'name': name,
                        'current': current,
                        'remote': line.startswith('remotes/')
                    })
            return branches
        else:
            raise Exception(f"Failed to list branches: {result['stderr']}")
    
    async def get_commit_history(self, limit: int = 10) -> List[Dict[str, str]]:
        """Get commit history."""
        command = ['log', '--oneline', '--decorate', f'-n{limit}']
        
        result = await self.run_git_command(command)
        
        if result['success']:
            commits = []
            for line in result['stdout'].split('\n'):
                if line.strip():
                    # Parse commit line: hash message (branch info)
                    parts = line.split(' ', 1)
                    if len(parts) >= 2:
                        hash_part = parts[0]
                        message_part = parts[1]
                        
                        # Extract branch info if present
                        branch_info = None
                        if '(' in message_part and ')' in message_part:
                            start = message_part.rfind('(')
                            end = message_part.rfind(')')
                            branch_info = message_part[start+1:end]
                            message_part = message_part[:start].strip()
                        
                        commits.append({
                            'hash': hash_part,
                            'message': message_part,
                            'branch': branch_info
                        })
            return commits
        else:
            raise Exception(f"Failed to get commit history: {result['stderr']}")
    
    async def add_remote(self, name: str, url: str) -> str:
        """Add remote repository."""
        result = await self.run_git_command(['remote', 'add', name, url])
        
        if result['success']:
            return f"✅ Remote '{name}' added: {url}"
        else:
            raise Exception(f"Failed to add remote: {result['stderr']}")
    
    async def push_changes(self, remote: str = "origin", branch: str = None, force: bool = False) -> str:
        """Push changes to remote."""
        command = ['push']
        if force:
            command.append('-f')
        
        if remote:
            command.append(remote)
            if branch:
                command.append(branch)
        
        result = await self.run_git_command(command)
        
        if result['success']:
            return f"✅ Changes pushed to {remote}"
        else:
            raise Exception(f"Failed to push: {result['stderr']}")
    
    async def pull_changes(self, remote: str = "origin", branch: str = None) -> str:
        """Pull changes from remote."""
        command = ['pull']
        if remote:
            command.append(remote)
            if branch:
                command.append(branch)
        
        result = await self.run_git_command(command)
        
        if result['success']:
            return f"✅ Changes pulled from {remote}"
        else:
            raise Exception(f"Failed to pull: {result['stderr']}")
    
    async def clone_repository(self, url: str, path: str = None, shallow: bool = False) -> str:
        """Clone a repository."""
        command = ['clone']
        if shallow:
            command.append('--depth=1')
        
        if path:
            command.append(url)
            command.append(path)
        else:
            # Extract repo name from URL for directory name
            repo_name = url.split('/')[-1].replace('.git', '')
            command.extend([url, repo_name])
        
        result = await self.run_git_command(command)
        
        if result['success']:
            return f"✅ Repository cloned successfully"
        else:
            raise Exception(f"Failed to clone repository: {result['stderr']}")
    
    async def get_blame_info(self, file_path: str) -> List[Dict[str, str]]:
        """Get blame information for a file."""
        result = await self.run_git_command(['blame', file_path])
        
        if result['success']:
            blame_lines = []
            for line in result['stdout'].split('\n'):
                if line.strip():
                    # Parse blame line format: hash line_number author time
                    parts = line.split(None, 4)
                    if len(parts) >= 4:
                        blame_lines.append({
                            'hash': parts[0],
                            'line': parts[2],
                            'author': parts[2] if len(parts) > 2 else 'Unknown',
                            'content': parts[4] if len(parts) > 4 else ''
                        })
            return blame_lines
        else:
            raise Exception(f"Failed to get blame info: {result['stderr']}")
    
    async def create_gitignore(self, project_type: str = "python") -> str:
        """Create appropriate .gitignore file."""
        gitignore_templates = {
            "python": """# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# C extensions
*.so

# Distribution / packaging
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
pip-wheel-metadata/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# PyInstaller
*.manifest
*.spec

# Installer logs
pip-log.txt
pip-delete-this-directory.txt

# Unit test / coverage reports
htmlcov/
.tox/
.nox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.py,cover
.hypothesis/
.pytest_cache/

# Virtual environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
""",
            "javascript": """# Dependencies
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Runtime data
pids
*.pid
*.seed
*.pid.lock

# Coverage directory used by tools like istanbul
coverage/

# nyc test coverage
.nyc_output

# Grunt intermediate storage
.grunt

# Bower dependency directory
bower_components

# node-waf configuration
.lock-wscript

# Compiled binary addons
build/Release

# Dependency directories
jspm_packages/

# Optional npm cache directory
.npm

# Optional eslint cache
.eslintcache

# Optional REPL history
.node_repl_history

# Output of 'npm pack'
*.tgz

# Yarn Integrity file
.yarn-integrity

# dotenv environment variables file
.env

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
""",
            "java": """# Compiled class file
*.class

# Log file
*.log

# BlueJ files
*.ctxt

# Mobile Tools for Java (J2ME)
.mtj.tmp/

# Package Files
*.jar
*.war
*.nar
*.ear
*.zip
*.tar.gz
*.rar

# virtual machine crash logs
hs_err_pid*
replay_pid*

# Maven
target/
pom.xml.tag
pom.xml.releaseBackup
pom.xml.versionsBackup
pom.xml.next
release.properties
dependency-reduced-pom.xml

# IDE
.idea/
*.iws
*.iml
*.ipr
.vscode/

# OS
.DS_Store
Thumbs.db
"""
        }
        
        template = gitignore_templates.get(project_type.lower(), gitignore_templates["python"])
        
        gitignore_path = ".gitignore"
        if os.path.exists(gitignore_path):
            return f"⚠️ .gitignore already exists at {gitignore_path}"
        
        try:
            with open(gitignore_path, 'w') as f:
                f.write(template)
            return f"✅ .gitignore created for {project_type} project"
        except Exception as e:
            raise Exception(f"Failed to create .gitignore: {e}")
    
    async def analyze_git_history(self, days: int = 30) -> Dict[str, Any]:
        """Analyze git history for insights."""
        command = ['log', '--since', f'{days} days ago', '--pretty=format:%H|%an|%ad|%s', '--date=short']
        
        result = await self.run_git_command(command)
        
        if not result['success']:
            raise Exception(f"Failed to analyze git history: {result['stderr']}")
        
        commits = []
        for line in result['stdout'].split('\n'):
            if line.strip():
                parts = line.split('|', 3)
                if len(parts) >= 4:
                    commits.append({
                        'hash': parts[0],
                        'author': parts[1],
                        'date': parts[2],
                        'message': parts[3]
                    })
        
        # Analyze patterns
        authors = {}
        for commit in commits:
            author = commit['author']
            if author not in authors:
                authors[author] = 0
            authors[author] += 1
        
        return {
            'total_commits': len(commits),
            'active_authors': len(authors),
            'most_active_author': max(authors.items(), key=lambda x: x[1]) if authors else None,
            'recent_commits': commits[:10]
        }