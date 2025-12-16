"""
GitHub MCP Server Integration for No-Code Agent System
"""

import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

from ..core.base_agent import BaseAgent
from ..utils.logger import get_logger


class GitHubMCPAgent(BaseAgent):
    """Agent that integrates with GitHub MCP Server for repository management"""
    
    def __init__(self, config: Dict[str, Any], settings):
        super().__init__(config, settings)
        self.logger = get_logger(__name__)
        self.mcp_process = None
        self.github_token = config.get('github_token') or settings.get_api_key('github')
        self.repository = config.get('repository', '')
        self.owner = config.get('owner', '')
        
    async def initialize(self):
        """Initialize GitHub MCP Agent"""
        self.logger.info("Initializing GitHub MCP Agent")
        
        if not self.github_token:
            self.logger.warning("No GitHub token provided for MCP integration")
            return
        
        # Initialize MCP connection
        await self._start_mcp_server()
        self.logger.info("GitHub MCP Agent initialized")
    
    async def _start_mcp_server(self):
        """Start the GitHub MCP server process"""
        try:
            import subprocess
            
            # Check if mcp is available
            mcp_cmd = self._get_mcp_command()
            
            # Start MCP server with GitHub integration
            self.mcp_process = subprocess.Popen(
                mcp_cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait a moment for startup
            await asyncio.sleep(2)
            
            if self.mcp_process.poll() is None:
                self.logger.info("GitHub MCP server started successfully")
            else:
                raise RuntimeError("MCP server failed to start")
                
        except Exception as e:
            self.logger.error(f"Failed to start GitHub MCP server: {e}")
            raise
    
    def _get_mcp_command(self) -> List[str]:
        """Get the MCP command based on installation"""
        # Try different possible MCP commands
        commands = [
            ["mcp", "run", "github"],
            ["npx", "-y", "@modelcontextprotocol/server-github"],
            ["node", "-e", "require('@modelcontextprotocol/server-github')"],
        ]
        
        for cmd in commands:
            try:
                import subprocess
                subprocess.run(cmd[:2], capture_output=True, check=True)
                return cmd
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        
        # Default fallback
        return ["python", "-m", "github_mcp_server"]
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process GitHub-related requests through MCP"""
        action = input_data.get('action', '')
        
        if not self.mcp_process:
            return {
                'status': 'error',
                'message': 'GitHub MCP server not initialized'
            }
        
        try:
            if action == 'create_repository':
                return await self._create_repository(input_data)
            elif action == 'list_repositories':
                return await self._list_repositories(input_data)
            elif action == 'create_issue':
                return await self._create_issue(input_data)
            elif action == 'list_issues':
                return await self._list_issues(input_data)
            elif action == 'create_pull_request':
                return await self._create_pull_request(input_data)
            elif action == 'get_repository_info':
                return await self._get_repository_info(input_data)
            elif action == 'commit_changes':
                return await self._commit_changes(input_data)
            elif action == 'create_branch':
                return await self._create_branch(input_data)
            elif action == 'sync_repository':
                return await self._sync_repository(input_data)
            else:
                return await self._generic_github_action(input_data)
                
        except Exception as e:
            error_info = self.handle_error(e, f"github_action_{action}")
            return {
                'status': 'error',
                'message': f'GitHub action failed: {str(e)}',
                'error_info': error_info
            }
    
    async def _create_repository(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new repository via MCP"""
        repo_data = {
            'name': input_data.get('name', ''),
            'description': input_data.get('description', ''),
            'private': input_data.get('private', False),
            'auto_init': input_data.get('auto_init', True)
        }
        
        # Send MCP request
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'create_repository',
                'arguments': repo_data
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'create_repository',
            'result': response,
            'repository': repo_data['name']
        }
    
    async def _list_repositories(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """List repositories via MCP"""
        filters = {
            'type': input_data.get('type', 'all'),  # all, owner, member
            'sort': input_data.get('sort', 'updated'),
            'direction': input_data.get('direction', 'desc'),
            'per_page': input_data.get('per_page', 30)
        }
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'list_repositories',
                'arguments': filters
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'list_repositories',
            'repositories': response.get('content', []),
            'count': len(response.get('content', []))
        }
    
    async def _create_issue(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an issue via MCP"""
        issue_data = {
            'title': input_data.get('title', ''),
            'body': input_data.get('body', ''),
            'labels': input_data.get('labels', []),
            'assignees': input_data.get('assignees', [])
        }
        
        # Get repository from input or config
        repo = input_data.get('repository', self.repository)
        owner = input_data.get('owner', self.owner)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'create_issue',
                'arguments': {
                    'owner': owner,
                    'repo': repo,
                    **issue_data
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'create_issue',
            'result': response,
            'issue_title': issue_data['title']
        }
    
    async def _list_issues(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """List issues via MCP"""
        filters = {
            'state': input_data.get('state', 'open'),  # open, closed, all
            'labels': input_data.get('labels', ''),
            'sort': input_data.get('sort', 'updated'),
            'direction': input_data.get('direction', 'desc'),
            'since': input_data.get('since', '')
        }
        
        repo = input_data.get('repository', self.repository)
        owner = input_data.get('owner', self.owner)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'list_issues',
                'arguments': {
                    'owner': owner,
                    'repo': repo,
                    **filters
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'list_issues',
            'issues': response.get('content', []),
            'count': len(response.get('content', []))
        }
    
    async def _create_pull_request(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a pull request via MCP"""
        pr_data = {
            'title': input_data.get('title', ''),
            'body': input_data.get('body', ''),
            'head': input_data.get('head', ''),
            'base': input_data.get('base', 'main')
        }
        
        repo = input_data.get('repository', self.repository)
        owner = input_data.get('owner', self.owner)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'create_pull_request',
                'arguments': {
                    'owner': owner,
                    'repo': repo,
                    **pr_data
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'create_pull_request',
            'result': response,
            'pr_title': pr_data['title']
        }
    
    async def _get_repository_info(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get repository information via MCP"""
        repo = input_data.get('repository', self.repository)
        owner = input_data.get('owner', self.owner)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'get_repository',
                'arguments': {
                    'owner': owner,
                    'repo': repo
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'get_repository_info',
            'repository_info': response.get('content', {})
        }
    
    async def _commit_changes(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Commit changes to repository via MCP"""
        commit_data = {
            'message': input_data.get('message', ''),
            'files': input_data.get('files', []),
            'branch': input_data.get('branch', 'main')
        }
        
        repo = input_data.get('repository', self.repository)
        owner = input_data.get('owner', self.owner)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'create_or_update_file',
                'arguments': {
                    'owner': owner,
                    'repo': repo,
                    **commit_data
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'commit_changes',
            'result': response,
            'commit_message': commit_data['message']
        }
    
    async def _create_branch(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a branch via MCP"""
        branch_data = {
            'name': input_data.get('name', ''),
            'from_branch': input_data.get('from_branch', 'main')
        }
        
        repo = input_data.get('repository', self.repository)
        owner = input_data.get('owner', self.owner)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'create_branch',
                'arguments': {
                    'owner': owner,
                    'repo': repo,
                    **branch_data
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'create_branch',
            'result': response,
            'branch_name': branch_data['name']
        }
    
    async def _sync_repository(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Sync local repository with remote via MCP"""
        repo = input_data.get('repository', self.repository)
        owner = input_data.get('owner', self.owner)
        local_path = input_data.get('local_path', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'clone_repository',
                'arguments': {
                    'owner': owner,
                    'repo': repo,
                    'local_path': local_path
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'sync_repository',
            'result': response,
            'repository': f"{owner}/{repo}"
        }
    
    async def _generic_github_action(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle generic GitHub actions via MCP"""
        action = input_data.get('action', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': action,
                'arguments': input_data
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': action,
            'result': response
        }
    
    async def _send_mcp_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Send request to MCP server and get response"""
        if not self.mcp_process:
            raise RuntimeError("MCP process not running")
        
        # Send request
        request_json = json.dumps(request) + '\n'
        self.mcp_process.stdin.write(request_json)
        self.mcp_process.stdin.flush()
        
        # Read response
        response_line = self.mcp_process.stdout.readline()
        if not response_line:
            raise RuntimeError("No response from MCP server")
        
        try:
            response = json.loads(response_line.strip())
            
            if 'error' in response:
                raise RuntimeError(f"MCP Error: {response['error']}")
            
            return response.get('result', {})
            
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Invalid JSON response: {e}")
    
    def get_github_status(self) -> Dict[str, Any]:
        """Get GitHub MCP server status"""
        return {
            'mcp_running': self.mcp_process is not None and self.mcp_process.poll() is None,
            'github_token_configured': bool(self.github_token),
            'default_repository': self.repository,
            'default_owner': self.owner,
            'available_actions': [
                'create_repository',
                'list_repositories', 
                'create_issue',
                'list_issues',
                'create_pull_request',
                'get_repository_info',
                'commit_changes',
                'create_branch',
                'sync_repository'
            ]
        }
    
    async def shutdown(self):
        """Shutdown GitHub MCP Agent"""
        if self.mcp_process:
            try:
                self.mcp_process.terminate()
                await asyncio.sleep(1)
                if self.mcp_process.poll() is None:
                    self.mcp_process.kill()
            except Exception as e:
                self.logger.error(f"Error shutting down MCP process: {e}")
        
        await super().shutdown()
        self.logger.info("GitHub MCP Agent shutdown complete")