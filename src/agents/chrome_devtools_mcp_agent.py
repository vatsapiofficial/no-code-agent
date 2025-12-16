"""
Chrome DevTools MCP Agent for No-Code Agent System

This agent integrates with the Chrome DevTools MCP server to provide
debugging capabilities and performance insights for AI agents.
"""

import asyncio
import json
import logging
import subprocess
from typing import Dict, Any, List, Optional
from pathlib import Path

from ..core.base_agent import BaseAgent
from ..utils.logger import get_logger


class ChromeDevToolsMCPAgent(BaseAgent):
    """Agent that integrates with Chrome DevTools MCP Server for debugging and performance analysis"""
    
    def __init__(self, config: Dict[str, Any], settings):
        super().__init__(config, settings)
        self.logger = get_logger(__name__)
        self.mcp_process = None
        self.node_version = config.get('node_version', '20.19+')
        self.package_name = config.get('package_name', 'chrome-devtools-mcp@latest')
        self.mobile_optimized = config.get('mobile_optimized', False)
        self.resource_limits = config.get('resource_limits', {})
        
    async def initialize(self):
        """Initialize Chrome DevTools MCP Agent"""
        self.logger.info("Initializing Chrome DevTools MCP Agent")
        
        # Check Node.js version
        if not await self._check_nodejs_version():
            raise RuntimeError(f"Node.js {self.node_version} or newer is required")
        
        # Install or verify Chrome DevTools MCP server
        await self._ensure_mcp_server_installed()
        
        # Start MCP server
        await self._start_mcp_server()
        
        self.logger.info("Chrome DevTools MCP Agent initialized")
    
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
            
            if major_version >= 20:
                self.logger.info(f"Node.js version {version} is compatible")
                return True
            else:
                self.logger.error(f"Node.js {version} is too old. Requires v20.19 or newer")
                return False
                
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.logger.error("Node.js is not installed or not in PATH")
            return False
    
    async def _ensure_mcp_server_installed(self):
        """Ensure Chrome DevTools MCP server is installed"""
        try:
            # Try to run the MCP server to see if it's installed
            cmd = ["npx", "-y", "chrome-devtools-mcp@latest", "--help"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                self.logger.info("Chrome DevTools MCP server is available")
                return
            else:
                raise RuntimeError(f"MCP server check failed: {result.stderr}")
                
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            self.logger.info("Installing Chrome DevTools MCP server...")
            
            # Install the MCP server
            install_cmd = ["npm", "install", "-g", "chrome-devtools-mcp"]
            if self.mobile_optimized:
                # For mobile optimization, use lighter installation
                install_cmd.extend(["--no-optional", "--production"])
            
            try:
                subprocess.run(install_cmd, check=True, timeout=120)
                self.logger.info("Chrome DevTools MCP server installed successfully")
            except subprocess.CalledProcessError as e:
                self.logger.error(f"Failed to install Chrome DevTools MCP server: {e}")
                raise
    
    async def _start_mcp_server(self):
        """Start the Chrome DevTools MCP server process"""
        try:
            cmd = ["npx", "-y", "chrome-devtools-mcp@latest"]
            
            # Add mobile optimizations
            env = {}
            if self.mobile_optimized:
                # Set resource limits for mobile devices
                env.update({
                    'CHROME_FLAGS': '--disable-web-security --disable-features=VizDisplayCompositor',
                    'NODE_OPTIONS': '--max-old-space-size=512',  # Limit memory usage
                    'PLAYWRIGHT_BROWSERS_PATH': './temp/browsers'  # Use local browser path
                })
            
            self.mcp_process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env={**dict(subprocess.os.environ), **env}
            )
            
            # Wait for startup
            await asyncio.sleep(3)
            
            if self.mcp_process.poll() is None:
                self.logger.info("Chrome DevTools MCP server started successfully")
            else:
                raise RuntimeError("MCP server failed to start")
                
        except Exception as e:
            self.logger.error(f"Failed to start Chrome DevTools MCP server: {e}")
            raise
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process Chrome DevTools requests through MCP"""
        action = input_data.get('action', '')
        
        if not self.mcp_process:
            return {
                'status': 'error',
                'message': 'Chrome DevTools MCP server not initialized'
            }
        
        try:
            if action == 'start_performance_trace':
                return await self._start_performance_trace(input_data)
            elif action == 'analyze_performance_trace':
                return await self._analyze_performance_trace(input_data)
            elif action == 'debug_page':
                return await self._debug_page(input_data)
            elif action == 'screenshot':
                return await self._take_screenshot(input_data)
            elif action == 'get_page_info':
                return await self._get_page_info(input_data)
            elif action == 'network_monitoring':
                return await self._monitor_network(input_data)
            elif action == 'console_logs':
                return await self._get_console_logs(input_data)
            elif action == 'dom_inspection':
                return await self._inspect_dom(input_data)
            elif action == 'mobile_testing':
                return await self._mobile_testing(input_data)
            else:
                return await self._generic_devtools_action(input_data)
                
        except Exception as e:
            error_info = self.handle_error(e, f"devtools_action_{action}")
            return {
                'status': 'error',
                'message': f'Chrome DevTools action failed: {str(e)}',
                'error_info': error_info
            }
    
    async def _start_performance_trace(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Start a performance trace for the given URL"""
        url = input_data.get('url', '')
        duration = input_data.get('duration', 10)  # seconds
        
        if not url:
            return {
                'status': 'error',
                'message': 'URL is required for performance trace'
            }
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'performance_start_trace',
                'arguments': {
                    'url': url,
                    'duration': duration,
                    'mobile': self.mobile_optimized
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'start_performance_trace',
            'result': response,
            'url': url,
            'duration': duration
        }
    
    async def _analyze_performance_trace(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a performance trace"""
        trace_data = input_data.get('trace_data', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'performance_analyze_trace',
                'arguments': {
                    'trace_data': trace_data
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'analyze_performance_trace',
            'analysis': response.get('content', {}),
            'recommendations': self._extract_performance_recommendations(response)
        }
    
    async def _debug_page(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Debug a web page"""
        url = input_data.get('url', '')
        debug_options = input_data.get('debug_options', {})
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'debug_page',
                'arguments': {
                    'url': url,
                    'options': debug_options,
                    'mobile': self.mobile_optimized
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'debug_page',
            'debug_info': response.get('content', {}),
            'issues_found': self._identify_issues(response)
        }
    
    async def _take_screenshot(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Take a screenshot of the current page"""
        url = input_data.get('url', '')
        options = input_data.get('options', {})
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'screenshot',
                'arguments': {
                    'url': url,
                    'options': options
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'screenshot',
            'screenshot_data': response.get('content', {}),
            'url': url
        }
    
    async def _get_page_info(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get comprehensive page information"""
        url = input_data.get('url', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'get_page_info',
                'arguments': {
                    'url': url,
                    'include_performance': True,
                    'include_accessibility': True,
                    'include_seo': True
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'get_page_info',
            'page_info': response.get('content', {}),
            'url': url
        }
    
    async def _monitor_network(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Monitor network activity"""
        url = input_data.get('url', '')
        duration = input_data.get('duration', 30)
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'network_monitoring',
                'arguments': {
                    'url': url,
                    'duration': duration
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'network_monitoring',
            'network_data': response.get('content', {}),
            'summary': self._analyze_network_data(response)
        }
    
    async def _get_console_logs(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get console logs and errors"""
        url = input_data.get('url', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'get_console_logs',
                'arguments': {
                    'url': url
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'get_console_logs',
            'console_data': response.get('content', {}),
            'errors': self._extract_errors(response)
        }
    
    async def _inspect_dom(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Inspect DOM structure"""
        url = input_data.get('url', '')
        selector = input_data.get('selector', '')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'dom_inspection',
                'arguments': {
                    'url': url,
                    'selector': selector
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'dom_inspection',
            'dom_data': response.get('content', {}),
            'accessibility_info': self._extract_accessibility_info(response)
        }
    
    async def _mobile_testing(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform mobile-specific testing"""
        url = input_data.get('url', '')
        device_emulation = input_data.get('device_emulation', 'iPhone')
        
        mcp_request = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'tools/call',
            'params': {
                'name': 'mobile_testing',
                'arguments': {
                    'url': url,
                    'device_emulation': device_emulation,
                    'mobile_optimized': self.mobile_optimized
                }
            }
        }
        
        response = await self._send_mcp_request(mcp_request)
        
        return {
            'status': 'success',
            'action': 'mobile_testing',
            'mobile_results': response.get('content', {}),
            'device': device_emulation,
            'mobile_issues': self._identify_mobile_issues(response)
        }
    
    async def _generic_devtools_action(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle generic Chrome DevTools actions"""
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
    def _extract_performance_recommendations(self, response: Dict[str, Any]) -> List[str]:
        """Extract performance recommendations from response"""
        # This would parse the MCP response and extract actionable recommendations
        recommendations = []
        content = response.get('content', {})
        
        if isinstance(content, dict):
            # Look for common performance metrics
            metrics = content.get('metrics', {})
            for metric, value in metrics.items():
                if metric == 'largest_contentful_paint' and value > 2.5:
                    recommendations.append("Optimize Largest Contentful Paint (LCP) - consider image optimization")
                elif metric == 'first_input_delay' and value > 100:
                    recommendations.append("Reduce First Input Delay (FID) - optimize JavaScript execution")
                elif metric == 'cumulative_layout_shift' and value > 0.1:
                    recommendations.append("Fix Cumulative Layout Shift (CLS) - add dimensions to images and videos")
        
        return recommendations
    
    def _identify_issues(self, response: Dict[str, Any]) -> List[str]:
        """Identify issues from debug response"""
        issues = []
        content = response.get('content', {})
        
        # Simple issue detection logic
        if 'console_errors' in content:
            issues.extend(content['console_errors'])
        
        if 'network_errors' in content:
            issues.extend(content['network_errors'])
        
        if 'accessibility_issues' in content:
            issues.extend(content['accessibility_issues'])
        
        return issues
    
    def _analyze_network_data(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze network monitoring data"""
        content = response.get('content', {})
        
        return {
            'total_requests': len(content.get('requests', [])),
            'total_size': sum(req.get('size', 0) for req in content.get('requests', [])),
            'slowest_requests': sorted(content.get('requests', []), 
                                     key=lambda x: x.get('duration', 0), reverse=True)[:5],
            'failed_requests': [req for req in content.get('requests', []) if req.get('failed')]
        }
    
    def _extract_errors(self, response: Dict[str, Any]) -> List[str]:
        """Extract errors from console logs"""
        content = response.get('content', {})
        logs = content.get('logs', [])
        
        errors = []
        for log in logs:
            if log.get('level') == 'error':
                errors.append(log.get('message', ''))
        
        return errors
    
    def _extract_accessibility_info(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Extract accessibility information from DOM inspection"""
        content = response.get('content', {})
        
        return {
            'accessibility_score': content.get('a11y_score', 0),
            'issues_found': content.get('a11y_issues', []),
            'missing_alt_text': len(content.get('images_without_alt', [])),
            'form_issues': content.get('form_issues', [])
        }
    
    def _identify_mobile_issues(self, response: Dict[str, Any]) -> List[str]:
        """Identify mobile-specific issues"""
        issues = []
        content = response.get('content', {})
        
        # Mobile-specific issue detection
        if content.get('viewport_issues'):
            issues.extend(content['viewport_issues'])
        
        if content.get('touch_target_issues'):
            issues.extend(content['touch_target_issues'])
        
        if content.get('font_size_issues'):
            issues.extend(content['font_size_issues'])
        
        return issues
    
    def get_devtools_status(self) -> Dict[str, Any]:
        """Get Chrome DevTools MCP server status"""
        return {
            'mcp_running': self.mcp_process is not None and self.mcp_process.poll() is None,
            'mobile_optimized': self.mobile_optimized,
            'node_version_required': self.node_version,
            'package_name': self.package_name,
            'resource_limits': self.resource_limits,
            'available_actions': [
                'start_performance_trace',
                'analyze_performance_trace',
                'debug_page',
                'screenshot',
                'get_page_info',
                'network_monitoring',
                'console_logs',
                'dom_inspection',
                'mobile_testing'
            ]
        }
    
    async def shutdown(self):
        """Shutdown Chrome DevTools MCP Agent"""
        if self.mcp_process:
            try:
                self.mcp_process.terminate()
                await asyncio.sleep(1)
                if self.mcp_process.poll() is None:
                    self.mcp_process.kill()
            except Exception as e:
                self.logger.error(f"Error shutting down MCP process: {e}")
        
        await super().shutdown()
        self.logger.info("Chrome DevTools MCP Agent shutdown complete")