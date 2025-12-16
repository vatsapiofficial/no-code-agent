"""
Playwright MCP Agent for No-Code Agent System

This agent integrates with the Playwright MCP server to provide
browser automation capabilities using accessibility trees.
"""

import asyncio
import json
import logging
import subprocess
from typing import Dict, Any, List, Optional
from pathlib import Path

from ..core.base_agent import BaseAgent
from ..utils.logger import get_logger


class PlaywrightMCPAgent(BaseAgent):
    """Agent that integrates with Playwright MCP Server for browser automation"""
    
    def __init__(self, config: Dict[str, Any], settings):
        super().__init__(config, settings)
        self.logger = get_logger(__name__)
        self.mcp_process = None
        self.node_version = config.get('node_version', '18+')
        self.package_name = config.get('package_name', '@playwright/mcp@latest')
        self.mobile_optimized = config.get('mobile_optimized', False)
        self.resource_limits = config.get('resource_limits', {})
        self.browser_options = config.get('browser_options', {})
        
    async def initialize(self):
        """Initialize Playwright MCP Agent"""
        self.logger.info("Initializing Playwright MCP Agent")
        
        # Check Node.js version
        if not await self._check_nodejs_version():
            raise RuntimeError(f"Node.js {self.node_version} or newer is required")
        
        # Install or verify Playwright MCP server
        await self._ensure_mcp_server_installed()
        
        # Install Playwright browsers if needed
        if not self.mobile_optimized:
            await self._install_playwright_browsers()
        
        # Start MCP server
        await self._start_mcp_server()
        
        self.logger.info("Playwright MCP Agent initialized")
    
    async def _check_nodejs_version(self) -> bool:
        """Check if Node.js version meets requirements"""
        try:
            result = subprocess.run(
                ["node", "--version"], 
                capture_output=True, 
                text=True, 
                check=True
            )
            version = result.stdout.strip().replace('v', '')
            major_version = int(version.split('.')[0])
            
            if major_version >= 18:
                self.logger.info(f"Node.js version {version} is compatible")
                return True
            else:
                self.logger.error(f"Node.js {version} is too old. Requires v18 or newer")
                return False
                
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.logger.error("Node.js is not installed or not in PATH")
            return False
    
    async def _ensure_mcp_server_installed(self):
        """Ensure Playwright MCP server is installed"""
        try:
            # Try to run the MCP server to see if it's installed
            cmd = ["npx", "-y", "@playwright/mcp@latest", "--help"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                self.logger.info("Playwright MCP server is available")
                return
            else:
                raise RuntimeError(f"MCP server check failed: {result.stderr}")
                
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            self.logger.info("Installing Playwright MCP server...")
            
            # Install the MCP server
            install_cmd = ["npm", "install", "-g", "@playwright/mcp"]
            if self.mobile_optimized:
                # For mobile optimization, use lighter installation
                install_cmd.extend(["--no-optional", "--production"])
            
            try:
                subprocess.run(install_cmd, check=True, timeout=120)
                self.logger.info("Playwright MCP server installed successfully")
            except subprocess.CalledProcessError as e:
                self.logger.error(f"Failed to install Playwright MCP server: {e}")
                raise
    
    async def _install_playwright_browsers(self):
        """Install Playwright browsers (skip for mobile optimization)"""
        if self.mobile_optimized:
            self.logger.info("Skipping browser installation for mobile optimization")
            return
        
        try:
            self.logger.info("Installing Playwright browsers...")
            cmd = ["npx", "playwright", "install", "--with-deps"]
            
            if self.resource_limits.get('skip_webkit', False):
                cmd.extend(["--skip-browser-download", "webkit"])
            
            subprocess.run(cmd, check=True, timeout=300)
            self.logger.info("Playwright browsers installed successfully")
            
        except subprocess.CalledProcessError as e:
            self.logger.warning(f"Failed to install Playwright browsers: {e}")
            # Continue without browsers for lightweight operation
    
    async def _start_mcp_server(self):
        """Start the Playwright MCP server process"""
        try:
            cmd = ["npx", "-y", "@playwright/mcp@latest"]
            
            # Add mobile optimizations
            env = {}
            if self.mobile_optimized:
                # Set resource limits for mobile devices
                env.update({
                    'PLAYWRIGHT_BROWSERS_PATH': './temp/browsers',
                    'PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD': '1',
                    'PW_TEST_SKIP_BROWSER_DOWNLOAD': '1'
                })
            
            # Add browser options
            browser_args = []
            for browser, options in self.browser_options.items():
                if browser == 'chromium':
                    browser_args.extend([
                        '--disable-web-security',
                        '--disable-features=VizDisplayCompositor',
                        '--no-sandbox',
                        '--disable-dev-shm-usage'
                    ])
            
            self.mcp_process = subprocess.Popen(
                cmd + browser_args,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env={**dict(subprocess.os.environ), **env}
            )
            
            # Wait for startup
            await asyncio.sleep(3)
            
            if self.mcp_process.poll() is None:
                self.logger.info("Playwright MCP server started successfully")
            else:
                raise RuntimeError("MCP server failed to start")
                
        except Exception as e:
            self.logger.error(f"Failed to start Playwright MCP server: {e}")
            raise
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process Playwright requests through MCP"""
        action = input_data.get('action', '')
        
        if not self.mcp_process:
            return {
                'status': 'error',
                'message': 'Playwright MCP server not initialized'
            }
        
        try:
            if action == 'navigate':
                return await self._navigate_to_page(input_data)
            elif action == 'get_accessibility_tree':
                return await self._get_accessibility_tree(input_data)
            elif action == 'click_element':
                return await self._click_element(input_data)
            elif action == 'type_text':
                return await self._type_text(input_data)
            elif action == 'take_snapshot':
                return await self._take_snapshot(input_data)
            elif action == 'extract_text':
                return await self._extract_text(input_data)
            elif action == 'wait_for_element':
                return await self._wait_for_element(input_data)
            elif action == 'scroll_page':
                return await self._scroll_page(input_data)
            elif action == 'get_page_metrics':
                return await self._get_page_metrics(input_data)
            elif action == 'mobile_interaction':
                return await self._mobile_interaction(input_data)
            elif action == 'form_automation':
                return await self._form_automation(input_data)
            else:
                return await self._generic_playwright_action(input_data)
                
        except Exception as e:
            error_info = self.handle_error(e, f"playwright_action_{action}")
            return {
                'status': 'error',
                'message': f'Playwright action failed: {str(e)}',
                'error_info': error_info
            }
    
    async def _navigate_to_page(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Navigate to a webpage"""
        url = input_data.get('url', '')
        wait_until = input_data.get('wait_until', 'load')
        timeout = input_data.get('timeout', 30000)
        
        if not url:
            return {
                'status': 'error',
                'message': 'URL is required for navigation'
            }
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'navigate',
                'arguments': {
                    'url': url,
                    'wait_until': wait_until,
                    'timeout': timeout,
                    'mobile': self.mobile_optimized
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'navigate',
            'result': response,
            'url': url,
            'title': response.get('title', ''),
            'final_url': response.get('final_url', url)
        }
    
    async def _get_accessibility_tree(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get accessibility tree of the page"""
        url = input_data.get('url', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'get_accessibility_tree',
                'arguments': {
                    'url': url
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'get_accessibility_tree',
            'accessibility_tree': response.get('content', {}),
            'element_count': self._count_elements(response.get('content', {})),
            'navigation_elements': self._find_navigation_elements(response.get('content', {}))
        }
    
    async def _click_element(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Click an element using accessibility tree"""
        url = input_data.get('url', '')
        element_description = input_data.get('element_description', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'click_element',
                'arguments': {
                    'url': url,
                    'element_description': element_description
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'click_element',
            'click_result': response.get('content', {}),
            'element_description': element_description
        }
    
    async def _type_text(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Type text into an element"""
        url = input_data.get('url', '')
        element_description = input_data.get('element_description', '')
        text = input_data.get('text', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'type_text',
                'arguments': {
                    'url': url,
                    'element_description': element_description,
                    'text': text
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'type_text',
            'type_result': response.get('content', {}),
            'text_entered': text
        }
    
    async def _take_snapshot(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Take a snapshot of the page state"""
        url = input_data.get('url', '')
        full_page = input_data.get('full_page', False)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'take_snapshot',
                'arguments': {
                    'url': url,
                    'full_page': full_page,
                    'mobile': self.mobile_optimized
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'take_snapshot',
            'snapshot_data': response.get('content', {}),
            'url': url
        }
    
    async def _extract_text(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract text content from the page"""
        url = input_data.get('url', '')
        selector = input_data.get('selector', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'extract_text',
                'arguments': {
                    'url': url,
                    'selector': selector
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'extract_text',
            'text_content': response.get('content', {}),
            'url': url
        }
    
    async def _wait_for_element(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Wait for an element to appear"""
        url = input_data.get('url', '')
        element_description = input_data.get('element_description', '')
        timeout = input_data.get('timeout', 10000)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'wait_for_element',
                'arguments': {
                    'url': url,
                    'element_description': element_description,
                    'timeout': timeout
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'wait_for_element',
            'wait_result': response.get('content', {}),
            'element_found': response.get('found', False)
        }
    
    async def _scroll_page(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Scroll the page"""
        url = input_data.get('url', '')
        direction = input_data.get('direction', 'down')
        amount = input_data.get('amount', 1)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'scroll_page',
                'arguments': {
                    'url': url,
                    'direction': direction,
                    'amount': amount
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'scroll_page',
            'scroll_result': response.get('content', {}),
            'direction': direction
        }
    
    async def _get_page_metrics(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get page performance and metrics"""
        url = input_data.get('url', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'get_page_metrics',
                'arguments': {
                    'url': url,
                    'include_performance': True
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'get_page_metrics',
            'metrics': response.get('content', {}),
            'performance_score': self._calculate_performance_score(response.get('content', {}))
        }
    
    async def _mobile_interaction(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform mobile-specific interactions"""
        url = input_data.get('url', '')
        device_type = input_data.get('device_type', 'iPhone')
        action = input_data.get('mobile_action', 'tap')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'mobile_interaction',
                'arguments': {
                    'url': url,
                    'device_type': device_type,
                    'action': action,
                    'mobile_optimized': self.mobile_optimized
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'mobile_interaction',
            'mobile_result': response.get('content', {}),
            'device_type': device_type
        }
    
    async def _form_automation(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Automate form filling and submission"""
        url = input_data.get('url', '')
        form_data = input_data.get('form_data', {})
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'form_automation',
                'arguments': {
                    'url': url,
                    'form_data': form_data
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'form_automation',
            'form_result': response.get('content', {}),
            'fields_filled': len(form_data)
        }
    
    async def _generic_playwright_action(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle generic Playwright actions"""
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
    
    # Helper methods for analysis
    def _count_elements(self, tree: Dict[str, Any]) -> int:
        """Count elements in accessibility tree"""
        count = 1  # Count the root element
        children = tree.get('children', [])
        for child in children:
            count += self._count_elements(child)
        return count
    
    def _find_navigation_elements(self, tree: Dict[str, Any]) -> List[str]:
        """Find navigation elements in accessibility tree"""
        nav_elements = []
        
        def traverse(node):
            role = node.get('role', '')
            name = node.get('name', '')
            
            if role in ['link', 'button', 'menuitem', 'tab']:
                nav_elements.append(name)
            
            for child in node.get('children', []):
                traverse(child)
        
        traverse(tree)
        return nav_elements
    
    def _calculate_performance_score(self, metrics: Dict[str, Any]) -> float:
        """Calculate a simple performance score"""
        # This is a simplified scoring based on common web vitals
        score = 100.0
        
        # Deduct points for poor metrics
        lcp = metrics.get('largest_contentful_paint', 0)
        if lcp > 2.5:
            score -= 20
        elif lcp > 4.0:
            score -= 40
        
        fid = metrics.get('first_input_delay', 0)
        if fid > 100:
            score -= 20
        elif fid > 300:
            score -= 40
        
        cls = metrics.get('cumulative_layout_shift', 0)
        if cls > 0.1:
            score -= 20
        elif cls > 0.25:
            score -= 40
        
        return max(0.0, score)
    
    def get_playwright_status(self) -> Dict[str, Any]:
        """Get Playwright MCP server status"""
        return {
            'mcp_running': self.mcp_process is not None and self.mcp_process.poll() is None,
            'mobile_optimized': self.mobile_optimized,
            'node_version_required': self.node_version,
            'package_name': self.package_name,
            'resource_limits': self.resource_limits,
            'available_actions': [
                'navigate',
                'get_accessibility_tree',
                'click_element',
                'type_text',
                'take_snapshot',
                'extract_text',
                'wait_for_element',
                'scroll_page',
                'get_page_metrics',
                'mobile_interaction',
                'form_automation'
            ]
        }
    
    async def shutdown(self):
        """Shutdown Playwright MCP Agent"""
        if self.mcp_process:
            try:
                self.mcp_process.terminate()
                await asyncio.sleep(1)
                if self.mcp_process.poll() is None:
                    self.mcp_process.kill()
            except Exception as e:
                self.logger.error(f"Error shutting down MCP process: {e}")
        
        await super().shutdown()
        self.logger.info("Playwright MCP Agent shutdown complete")