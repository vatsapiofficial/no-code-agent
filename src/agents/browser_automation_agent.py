"""
Browser Automation Agent - Unified interface for Chrome DevTools and Playwright MCP

This agent coordinates between Chrome DevTools MCP and Playwright MCP servers
to provide comprehensive browser automation capabilities with mobile optimization.
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime

from ..core.base_agent import BaseAgent
from .chrome_devtools_mcp_agent import ChromeDevToolsMCPAgent
from .playwright_mcp_agent import PlaywrightMCPAgent
from ..utils.logger import get_logger


class BrowserAutomationAgent(BaseAgent):
    """Unified browser automation agent using both Chrome DevTools and Playwright MCP"""
    
    def __init__(self, config: Dict[str, Any], settings):
        super().__init__(config, settings)
        self.logger = get_logger(__name__)
        
        # Mobile optimization settings
        self.mobile_optimized = config.get('mobile_optimized', False)
        self.termux_mode = config.get('termux_mode', False)
        self.resource_limits = config.get('resource_limits', {})
        
        # Agent configurations
        self.chrome_config = config.get('chrome_devtools', {})
        self.playwright_config = config.get('playwright', {})
        
        # Initialize sub-agents
        self.chrome_agent: Optional[ChromeDevToolsMCPAgent] = None
        self.playwright_agent: Optional[PlaywrightMCPAgent] = None
        
        # Performance tracking
        self.performance_history: List[Dict[str, Any]] = []
        
    async def initialize(self):
        """Initialize Browser Automation Agent and sub-agents"""
        self.logger.info("Initializing Browser Automation Agent")
        
        # Configure mobile optimizations
        await self._configure_mobile_optimizations()
        
        # Initialize Chrome DevTools MCP agent
        if self.chrome_config.get('enabled', True):
            try:
                self.chrome_agent = ChromeDevToolsMCPAgent(
                    {**self.chrome_config, 'mobile_optimized': self.mobile_optimized},
                    self.settings
                )
                await self.chrome_agent.start()
                self.logger.info("Chrome DevTools MCP Agent initialized")
            except Exception as e:
                self.logger.warning(f"Failed to initialize Chrome DevTools MCP: {e}")
        
        # Initialize Playwright MCP agent
        if self.playwright_config.get('enabled', True):
            try:
                self.playwright_agent = PlaywrightMCPAgent(
                    {**self.playwright_config, 'mobile_optimized': self.mobile_optimized},
                    self.settings
                )
                await self.playwright_agent.start()
                self.logger.info("Playwright MCP Agent initialized")
            except Exception as e:
                self.logger.warning(f"Failed to initialize Playwright MCP: {e}")
        
        # Validate at least one agent is available
        if not self.chrome_agent and not self.playwright_agent:
            raise RuntimeError("No browser automation agents could be initialized")
        
        self.logger.info("Browser Automation Agent initialized successfully")
    
    async def _configure_mobile_optimizations(self):
        """Configure optimizations for mobile devices like Termux"""
        if self.mobile_optimized:
            self.logger.info("Configuring mobile optimizations...")
            
            # Set resource limits
            if not self.resource_limits:
                self.resource_limits = {
                    'max_memory_mb': 256 if self.termux_mode else 512,
                    'max_cpu_percent': 50 if self.termux_mode else 80,
                    'timeout_multiplier': 2 if self.termux_mode else 1,
                    'concurrent_sessions': 1 if self.termux_mode else 3,
                    'browser_cache_size_mb': 50 if self.termux_mode else 100
                }
            
            # Apply Termux-specific optimizations
            if self.termux_mode:
                self.logger.info("Applying Termux-specific optimizations")
                # Disable heavy features for Termux
                self.chrome_config.setdefault('resource_limits', {}).update({
                    'skip_webkit': True,
                    'headless_only': True,
                    'disable_gpu': True
                })
                
                self.playwright_config.setdefault('resource_limits', {}).update({
                    'skip_webkit': True,
                    'skip_firefox': True,
                    'headless_only': True
                })
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process browser automation requests"""
        action = input_data.get('action', '')
        preferred_agent = input_data.get('agent', 'auto')  # 'chrome', 'playwright', 'auto'
        
        start_time = datetime.now()
        
        try:
            # Route to appropriate agent
            if preferred_agent == 'chrome' and self.chrome_agent:
                result = await self._process_with_chrome(input_data)
            elif preferred_agent == 'playwright' and self.playwright_agent:
                result = await self._process_with_playwright(input_data)
            elif preferred_agent == 'auto':
                result = await self._process_auto_routing(input_data)
            else:
                return {
                    'status': 'error',
                    'message': f'Preferred agent {preferred_agent} not available'
                }
            
            # Add performance metrics
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            result['performance'] = {
                'duration_seconds': duration,
                'timestamp': start_time.isoformat(),
                'mobile_optimized': self.mobile_optimized,
                'termux_mode': self.termux_mode
            }
            
            # Store in performance history
            self.performance_history.append({
                'action': action,
                'duration': duration,
                'timestamp': start_time.isoformat(),
                'success': result.get('status') == 'success'
            })
            
            # Keep history size manageable
            if len(self.performance_history) > 100:
                self.performance_history = self.performance_history[-50:]
            
            return result
            
        except Exception as e:
            error_info = self.handle_error(e, f"browser_automation_{action}")
            return {
                'status': 'error',
                'message': f'Browser automation failed: {str(e)}',
                'error_info': error_info
            }
    
    async def _process_with_chrome(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process request using Chrome DevTools MCP"""
        if not self.chrome_agent:
            raise RuntimeError("Chrome DevTools MCP agent not available")
        
        return await self.chrome_agent.process(input_data)
    
    async def _process_with_playwright(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process request using Playwright MCP"""
        if not self.playwright_agent:
            raise RuntimeError("Playwright MCP agent not available")
        
        return await self.playwright_agent.process(input_data)
    
    async def _process_auto_routing(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Automatically route request to the best available agent"""
        action = input_data.get('action', '')
        
        # Define routing logic
        chrome_actions = [
            'start_performance_trace',
            'analyze_performance_trace',
            'debug_page',
            'network_monitoring',
            'console_logs',
            'mobile_testing'
        ]
        
        playwright_actions = [
            'navigate',
            'get_accessibility_tree',
            'click_element',
            'type_text',
            'take_snapshot',
            'extract_text',
            'wait_for_element',
            'scroll_page',
            'form_automation'
        ]
        
        # Route based on action type
        if action in chrome_actions:
            if self.chrome_agent:
                return await self._process_with_chrome(input_data)
            elif self.playwright_agent:
                # Fallback to Playwright for similar functionality
                fallback_action = self._map_chrome_to_playwright_action(action)
                fallback_data = {**input_data, 'action': fallback_action}
                return await self._process_with_playwright(fallback_data)
        
        elif action in playwright_actions:
            if self.playwright_agent:
                return await self._process_with_playwright(input_data)
            elif self.chrome_agent:
                # Fallback to Chrome for similar functionality
                fallback_action = self._map_playwright_to_chrome_action(action)
                fallback_data = {**input_data, 'action': fallback_action}
                return await self._process_with_chrome(fallback_data)
        
        # For other actions, try Chrome first, then Playwright
        if self.chrome_agent:
            try:
                return await self._process_with_chrome(input_data)
            except Exception:
                pass
        
        if self.playwright_agent:
            return await self._process_with_playwright(input_data)
        
        raise RuntimeError("No suitable agent available for action: " + action)
    
    def _map_chrome_to_playwright_action(self, chrome_action: str) -> str:
        """Map Chrome DevTools actions to Playwright equivalents"""
        mapping = {
            'debug_page': 'navigate',
            'take_screenshot': 'take_snapshot',
            'get_page_info': 'get_page_metrics',
            'dom_inspection': 'get_accessibility_tree'
        }
        return mapping.get(chrome_action, 'navigate')
    
    def _map_playwright_to_chrome_action(self, playwright_action: str) -> str:
        """Map Playwright actions to Chrome DevTools equivalents"""
        mapping = {
            'navigate': 'debug_page',
            'take_snapshot': 'take_screenshot',
            'get_accessibility_tree': 'dom_inspection',
            'get_page_metrics': 'get_page_info'
        }
        return mapping.get(playwright_action, 'debug_page')
    
    async def comprehensive_web_analysis(self, url: str, analysis_type: str = "full") -> Dict[str, Any]:
        """Perform comprehensive web analysis using both agents"""
        self.logger.info(f"Starting comprehensive web analysis for {url}")
        
        results = {}
        
        # Use Chrome DevTools for performance and debugging
        if self.chrome_agent:
            try:
                chrome_tasks = []
                
                if analysis_type in ["full", "performance", "debug"]:
                    chrome_tasks.extend([
                        self.chrome_agent.process({
                            'action': 'start_performance_trace',
                            'url': url,
                            'duration': 10
                        }),
                        self.chrome_agent.process({
                            'action': 'debug_page',
                            'url': url
                        }),
                        self.chrome_agent.process({
                            'action': 'get_page_info',
                            'url': url
                        })
                    ])
                
                chrome_results = await asyncio.gather(*chrome_tasks, return_exceptions=True)
                results['chrome_devtools'] = {
                    'performance_trace': chrome_results[0] if len(chrome_results) > 0 else None,
                    'debug_info': chrome_results[1] if len(chrome_results) > 1 else None,
                    'page_info': chrome_results[2] if len(chrome_results) > 2 else None
                }
                
            except Exception as e:
                self.logger.warning(f"Chrome DevTools analysis failed: {e}")
                results['chrome_devtools'] = {'error': str(e)}
        
        # Use Playwright for automation and accessibility
        if self.playwright_agent:
            try:
                playwright_tasks = []
                
                if analysis_type in ["full", "accessibility", "automation"]:
                    playwright_tasks.extend([
                        self.playwright_agent.process({
                            'action': 'navigate',
                            'url': url
                        }),
                        self.playwright_agent.process({
                            'action': 'get_accessibility_tree',
                            'url': url
                        }),
                        self.playwright_agent.process({
                            'action': 'get_page_metrics',
                            'url': url
                        })
                    ])
                
                playwright_results = await asyncio.gather(*playwright_tasks, return_exceptions=True)
                results['playwright'] = {
                    'navigation': playwright_results[0] if len(playwright_results) > 0 else None,
                    'accessibility': playwright_results[1] if len(playwright_results) > 1 else None,
                    'metrics': playwright_results[2] if len(playwright_results) > 2 else None
                }
                
            except Exception as e:
                self.logger.warning(f"Playwright analysis failed: {e}")
                results['playwright'] = {'error': str(e)}
        
        # Generate comprehensive report
        comprehensive_report = self._generate_comprehensive_report(results, url)
        
        return {
            'status': 'success',
            'action': 'comprehensive_web_analysis',
            'url': url,
            'analysis_type': analysis_type,
            'results': results,
            'comprehensive_report': comprehensive_report,
            'mobile_optimized': self.mobile_optimized,
            'termux_mode': self.termux_mode
        }
    
    def _generate_comprehensive_report(self, results: Dict[str, Any], url: str) -> Dict[str, Any]:
        """Generate a comprehensive analysis report"""
        report = {
            'url': url,
            'analysis_timestamp': datetime.now().isoformat(),
            'summary': {},
            'recommendations': [],
            'issues_found': [],
            'performance_score': 0,
            'accessibility_score': 0,
            'seo_score': 0
        }
        
        # Analyze Chrome DevTools results
        chrome_results = results.get('chrome_devtools', {})
        if chrome_results and 'error' not in chrome_results:
            # Performance analysis
            perf_trace = chrome_results.get('performance_trace')
            if perf_trace and perf_trace.get('status') == 'success':
                report['performance_score'] = self._calculate_performance_score(perf_trace.get('analysis', {}))
            
            # Debug info analysis
            debug_info = chrome_results.get('debug_info')
            if debug_info and debug_info.get('status') == 'success':
                issues = debug_info.get('issues_found', [])
                report['issues_found'].extend(issues)
        
        # Analyze Playwright results
        playwright_results = results.get('playwright', {})
        if playwright_results and 'error' not in playwright_results:
            # Accessibility analysis
            accessibility = playwright_results.get('accessibility')
            if accessibility and accessibility.get('status') == 'success':
                a11y_info = accessibility.get('accessibility_info', {})
                report['accessibility_score'] = a11y_info.get('accessibility_score', 0)
                
                # Add accessibility issues
                a11y_issues = a11y_info.get('issues_found', [])
                report['issues_found'].extend([f"Accessibility: {issue}" for issue in a11y_issues])
            
            # Metrics analysis
            metrics = playwright_results.get('metrics')
            if metrics and metrics.get('status') == 'success':
                page_metrics = metrics.get('metrics', {})
                perf_score = metrics.get('performance_score', 0)
                report['performance_score'] = max(report['performance_score'], perf_score)
        
        # Generate recommendations
        report['recommendations'] = self._generate_recommendations(report)
        
        # Calculate overall score
        scores = [report['performance_score'], report['accessibility_score'], report['seo_score']]
        report['overall_score'] = sum(scores) / len(scores) if scores else 0
        
        return report
    
    def _calculate_performance_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate performance score from analysis"""
        # Simplified scoring based on web vitals
        score = 100.0
        
        # This would parse actual performance metrics
        # For now, return a placeholder
        return max(0.0, min(100.0, score))
    
    def _generate_recommendations(self, report: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Performance recommendations
        if report['performance_score'] < 70:
            recommendations.append("Consider optimizing page loading speed and reducing bundle sizes")
            recommendations.append("Implement lazy loading for images and content")
        
        # Accessibility recommendations
        if report['accessibility_score'] < 80:
            recommendations.append("Add alt text to all images")
            recommendations.append("Ensure proper heading structure (h1, h2, h3)")
            recommendations.append("Improve color contrast for better readability")
        
        # General recommendations
        if len(report['issues_found']) > 5:
            recommendations.append("Address the identified issues to improve user experience")
        
        return recommendations
    
    async def mobile_browser_testing(self, url: str, device_type: str = "iPhone") -> Dict[str, Any]:
        """Perform mobile-specific browser testing"""
        self.logger.info(f"Starting mobile testing for {url} on {device_type}")
        
        results = {}
        
        # Test with Chrome DevTools (mobile emulation)
        if self.chrome_agent:
            try:
                chrome_mobile_result = await self.chrome_agent.process({
                    'action': 'mobile_testing',
                    'url': url,
                    'device_emulation': device_type
                })
                results['chrome_mobile'] = chrome_mobile_result
            except Exception as e:
                results['chrome_mobile'] = {'error': str(e)}
        
        # Test with Playwright (mobile interaction)
        if self.playwright_agent:
            try:
                playwright_mobile_result = await self.playwright_agent.process({
                    'action': 'mobile_interaction',
                    'url': url,
                    'device_type': device_type,
                    'mobile_action': 'comprehensive_test'
                })
                results['playwright_mobile'] = playwright_mobile_result
            except Exception as e:
                results['playwright_mobile'] = {'error': str(e)}
        
        # Generate mobile testing report
        mobile_report = self._generate_mobile_report(results, url, device_type)
        
        return {
            'status': 'success',
            'action': 'mobile_browser_testing',
            'url': url,
            'device_type': device_type,
            'results': results,
            'mobile_report': mobile_report,
            'termux_optimized': self.termux_mode
        }
    
    def _generate_mobile_report(self, results: Dict[str, Any], url: str, device_type: str) -> Dict[str, Any]:
        """Generate mobile testing report"""
        report = {
            'url': url,
            'device_type': device_type,
            'test_timestamp': datetime.now().isoformat(),
            'mobile_issues': [],
            'responsive_design_score': 0,
            'touch_friendliness_score': 0,
            'performance_on_mobile': 0
        }
        
        # Analyze Chrome mobile results
        chrome_results = results.get('chrome_mobile', {})
        if chrome_results and chrome_results.get('status') == 'success':
            mobile_issues = chrome_results.get('mobile_issues', [])
            report['mobile_issues'].extend(mobile_issues)
        
        # Analyze Playwright mobile results
        playwright_results = results.get('playwright_mobile', {})
        if playwright_results and playwright_results.get('status') == 'success':
            # Extract mobile-specific metrics
            mobile_result = playwright_results.get('mobile_result', {})
            report['responsive_design_score'] = mobile_result.get('responsive_score', 0)
            report['touch_friendliness_score'] = mobile_result.get('touch_score', 0)
            report['performance_on_mobile'] = mobile_result.get('mobile_performance', 0)
        
        return report
    
    def get_browser_automation_status(self) -> Dict[str, Any]:
        """Get comprehensive status of browser automation"""
        status = {
            'mobile_optimized': self.mobile_optimized,
            'termux_mode': self.termux_mode,
            'resource_limits': self.resource_limits,
            'performance_history_count': len(self.performance_history)
        }
        
        # Chrome DevTools status
        if self.chrome_agent:
            status['chrome_devtools'] = self.chrome_agent.get_devtools_status()
        else:
            status['chrome_devtools'] = {'available': False}
        
        # Playwright status
        if self.playwright_agent:
            status['playwright'] = self.playwright_agent.get_playwright_status()
        else:
            status['playwright'] = {'available': False}
        
        # Combined capabilities
        available_agents = sum([
            1 if self.chrome_agent else 0,
            1 if self.playwright_agent else 0
        ])
        
        status['available_agents'] = available_agents
        status['total_capabilities'] = len(status.get('chrome_devtools', {}).get('available_actions', [])) + \
                                     len(status.get('playwright', {}).get('available_actions', []))
        
        return status
    
    def get_performance_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get performance history"""
        return self.performance_history[-limit:] if self.performance_history else []
    
    async def shutdown(self):
        """Shutdown browser automation agent and sub-agents"""
        self.logger.info("Shutting down Browser Automation Agent")
        
        # Shutdown Chrome DevTools agent
        if self.chrome_agent:
            await self.chrome_agent.shutdown()
        
        # Shutdown Playwright agent
        if self.playwright_agent:
            await self.playwright_agent.shutdown()
        
        await super().shutdown()
        self.logger.info("Browser Automation Agent shutdown complete")