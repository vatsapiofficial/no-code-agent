"""
Mobile Optimization Utilities for No-Code Agent System

This module provides utilities for optimizing the No-Code Agent System
for lightweight devices like Android Termux, with resource constraints
and mobile-specific considerations.
"""

import asyncio
import logging
import os
import platform
import psutil
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple


class MobileOptimizer:
    """Utility class for mobile optimization"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.is_termux = self._detect_termux()
        self.is_android = self._detect_android()
        self.device_info = self._get_device_info()
        
    def _detect_termux(self) -> bool:
        """Detect if running in Termux"""
        return (
            os.path.exists('/data/data/com.termux') or
            os.environ.get('TERMUX_VERSION') is not None or
            'termux' in os.environ.get('PREFIX', '').lower()
        )
    
    def _detect_android(self) -> bool:
        """Detect if running on Android"""
        return (
            self.is_termux or
            os.path.exists('/system/build.prop') or
            'android' in platform.platform().lower()
        )
    
    def _get_device_info(self) -> Dict[str, Any]:
        """Get device information"""
        info = {
            'platform': platform.platform(),
            'system': platform.system(),
            'is_termux': self.is_termux,
            'is_android': self.is_android,
            'architecture': platform.machine(),
            'python_version': platform.python_version(),
        }
        
        # Add resource information if available
        try:
            # Get memory info
            memory = psutil.virtual_memory()
            info['memory'] = {
                'total_gb': round(memory.total / (1024**3), 2),
                'available_gb': round(memory.available / (1024**3), 2),
                'percent_used': memory.percent
            }
            
            # Get CPU info
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            info['cpu'] = {
                'count': cpu_count,
                'frequency_mhz': round(cpu_freq.current) if cpu_freq else None,
                'usage_percent': psutil.cpu_percent(interval=1)
            }
            
        except Exception as e:
            self.logger.warning(f"Could not get device resource info: {e}")
            info['resource_info_error'] = str(e)
        
        return info
    
    def get_resource_limits(self) -> Dict[str, Any]:
        """Get optimized resource limits based on device capabilities"""
        memory_gb = self.device_info.get('memory', {}).get('total_gb', 4)
        cpu_count = self.device_info.get('cpu', {}).get('count', 2)
        
        # Base limits for different memory tiers
        if memory_gb <= 2:
            # Very constrained devices (old phones, etc.)
            limits = {
                'max_memory_mb': 512,
                'max_cpu_percent': 30,
                'timeout_multiplier': 3,
                'concurrent_sessions': 1,
                'browser_cache_size_mb': 25,
                'max_file_size_mb': 10,
                'log_level': 'WARNING',
                'disable_gpu': True,
                'headless_only': True,
                'skip_webkit': True,
                'skip_firefox': True
            }
        elif memory_gb <= 4:
            # Moderately constrained devices
            limits = {
                'max_memory_mb': 1024,
                'max_cpu_percent': 50,
                'timeout_multiplier': 2,
                'concurrent_sessions': 2,
                'browser_cache_size_mb': 50,
                'max_file_size_mb': 25,
                'log_level': 'INFO',
                'disable_gpu': True,
                'headless_only': True,
                'skip_webkit': True
            }
        else:
            # Higher-end devices
            limits = {
                'max_memory_mb': 2048,
                'max_cpu_percent': 70,
                'timeout_multiplier': 1,
                'concurrent_sessions': 3,
                'browser_cache_size_mb': 100,
                'max_file_size_mb': 50,
                'log_level': 'INFO',
                'disable_gpu': False,
                'headless_only': False,
                'skip_webkit': False
            }
        
        # Apply Termux-specific optimizations
        if self.is_termux:
            limits.update({
                'max_memory_mb': min(limits['max_memory_mb'], 1024),
                'max_cpu_percent': min(limits['max_cpu_percent'], 50),
                'timeout_multiplier': max(limits['timeout_multiplier'], 2),
                'concurrent_sessions': min(limits['concurrent_sessions'], 2),
                'browser_cache_size_mb': min(limits['browser_cache_size_mb'], 50),
                'headless_only': True,
                'skip_webkit': True,
                'skip_firefox': True,
                'disable_gpu': True
            })
        
        return limits
    
    def get_termux_optimizations(self) -> Dict[str, Any]:
        """Get Termux-specific optimizations"""
        if not self.is_termux:
            return {}
        
        return {
            # Environment variables
            'env_vars': {
                'TERMUX_VERSION': os.environ.get('TERMUX_VERSION', ''),
                'PREFIX': os.environ.get('PREFIX', ''),
                'TMPDIR': '/data/data/com.termux/files/usr/tmp',
                'HOME': os.environ.get('HOME', ''),
                'PATH': os.environ.get('PATH', '')
            },
            
            # Package management
            'package_manager': 'pkg',
            'recommended_packages': [
                'nodejs',
                'npm',
                'python',
                'git',
                'curl',
                'wget',
                'openssh'
            ],
            
            # Storage paths
            'storage_paths': {
                'home': os.path.expanduser('~'),
                'tmp': '/data/data/com.termux/files/usr/tmp',
                'cache': '/data/data/com.termux/files/usr/tmp/cache',
                'logs': '/data/data/com.termux/files/usr/tmp/logs'
            },
            
            # Performance optimizations
            'performance': {
                'ulimit_settings': {
                    'nofile': 1024,  # File descriptors
                    'nproc': 512     # Processes
                },
                'node_options': '--max-old-space-size=512',
                'python_optimizations': [
                    '-O',  # Optimize bytecode
                    '-s'   # Don't write .pyc files
                ]
            },
            
            # Browser-specific optimizations
            'browser_optimizations': {
                'chromium_flags': [
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-gpu',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor',
                    '--single-process',
                    '--no-zygote'
                ],
                'playwright_options': {
                    'headless': True,
                    'args': ['--no-sandbox', '--disable-setuid-sandbox']
                }
            }
        }
    
    def get_battery_optimization_config(self) -> Dict[str, Any]:
        """Get battery optimization configuration"""
        return {
            'power_saving': {
                'reduce_cpu_usage': True,
                'limit_network_requests': True,
                'batch_operations': True,
                'cache_aggressively': True,
                'reduce_logging': True
            },
            
            'timeout_adjustments': {
                'request_timeout': 30,  # Increased for slow connections
                'page_load_timeout': 60,
                'element_wait_timeout': 20,
                'script_timeout': 15
            },
            
            'resource_management': {
                'cleanup_interval_minutes': 30,
                'max_cache_age_hours': 24,
                'max_log_files': 5,
                'compress_old_logs': True
            },
            
            'network_optimization': {
                'connection_timeout': 45,
                'retry_attempts': 2,
                'retry_delay': 5,
                'use_keep_alive': True
            }
        }
    
    def configure_nodejs_for_mobile(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Configure Node.js settings for mobile optimization"""
        node_config = config.copy()
        
        # Set Node.js options for mobile
        node_options = [
            '--max-old-space-size=512',  # Limit heap size
            '--optimize-for-size',       # Optimize for size
            '--memory-usage'             # Track memory usage
        ]
        
        # Add mobile-specific flags for Termux
        if self.is_termux:
            node_options.extend([
                '--no-deprecation',
                '--trace-warnings'
            ])
        
        node_config['node_options'] = ' '.join(node_options)
        
        # NPM configuration for mobile
        node_config['npm_config'] = {
            'cache': './temp/npm-cache',
            'tmp': './temp/npm-tmp',
            'progress': False,
            'loglevel': 'error',
            'audit': False,
            'fund': False
        }
        
        return node_config
    
    def configure_python_for_mobile(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Configure Python settings for mobile optimization"""
        python_config = config.copy()
        
        # Python optimization flags
        python_config['python_flags'] = [
            '-O',          # Optimize bytecode
            '-B',          # Don't write bytecode
            '-s',          # Don't write .pyc files
            '-u',          # Unbuffered stdout/stderr
            '--quiet'      # Reduce noise
        ]
        
        # Environment variables for mobile
        python_config['env_vars'] = {
            'PYTHONDONTWRITEBYTECODE': '1',
            'PYTHONUNBUFFERED': '1',
            'PYTHONIOENCODING': 'utf-8',
            'TMPDIR': './temp',
            'HOME': os.path.expanduser('~')
        }
        
        return python_config
    
    def get_browser_launch_config(self, browser_type: str = "chromium") -> Dict[str, Any]:
        """Get browser launch configuration optimized for mobile"""
        base_config = {
            'headless': True,
            'args': [
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor',
                '--disable-background-timer-throttling',
                '--disable-backgrounding-occluded-windows',
                '--disable-renderer-backgrounding',
                '--disable-extensions',
                '--disable-plugins',
                '--disable-translate',
                '--disable-ipc-flooding-protection'
            ]
        }
        
        if self.is_termux:
            # Additional Termux-specific optimizations
            base_config['args'].extend([
                '--single-process',
                '--no-zygote',
                '--disable-logging',
                '--disable-breakpad',
                '--disable-in-process-stack-traces'
            ])
            
            # Reduce memory usage
            base_config['args'].extend([
                '--max_old_space_size=256',
                '--max_semi_space_size=16',
                '--initial_old_space_size=16'
            ])
        
        if browser_type == "chromium":
            base_config['args'].extend([
                '--disable-background-mode',
                '--disable-default-apps',
                '--disable-sync'
            ])
        
        return base_config
    
    def monitor_resource_usage(self) -> Dict[str, Any]:
        """Monitor current resource usage"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk = psutil.disk_usage('.')
            
            # Process info
            process = psutil.Process()
            
            return {
                'timestamp': asyncio.get_event_loop().time(),
                'cpu_percent': cpu_percent,
                'memory': {
                    'total_gb': round(memory.total / (1024**3), 2),
                    'used_gb': round(memory.used / (1024**3), 2),
                    'available_gb': round(memory.available / (1024**3), 2),
                    'percent': memory.percent
                },
                'disk': {
                    'total_gb': round(disk.total / (1024**3), 2),
                    'used_gb': round(disk.used / (1024**3), 2),
                    'free_gb': round(disk.free / (1024**3), 2),
                    'percent': round((disk.used / disk.total) * 100, 2)
                },
                'process': {
                    'memory_mb': round(process.memory_info().rss / (1024*1024), 2),
                    'cpu_percent': process.cpu_percent(),
                    'num_threads': process.num_threads()
                }
            }
            
        except Exception as e:
            self.logger.warning(f"Could not monitor resource usage: {e}")
            return {'error': str(e)}
    
    def should_apply_resource_limits(self) -> bool:
        """Determine if resource limits should be applied"""
        memory_gb = self.device_info.get('memory', {}).get('total_gb', 8)
        cpu_count = self.device_info.get('cpu', {}).get('count', 4)
        
        # Apply limits if device is constrained
        return (
            memory_gb <= 4 or
            cpu_count <= 2 or
            self.is_termux or
            self.device_info.get('memory', {}).get('percent_used', 0) > 80
        )
    
    def get_optimized_config(self) -> Dict[str, Any]:
        """Get a complete optimized configuration"""
        resource_limits = self.get_resource_limits()
        termux_opts = self.get_termux_optimizations()
        battery_opts = self.get_battery_optimization_config()
        
        config = {
            'mobile_optimized': True,
            'termux_mode': self.is_termux,
            'resource_limits': resource_limits,
            'termux_optimizations': termux_opts,
            'battery_optimization': battery_opts,
            'device_info': self.device_info,
            'nodejs_config': self.configure_nodejs_for_mobile({}),
            'python_config': self.configure_python_for_mobile({}),
            'browser_config': self.get_browser_launch_config()
        }
        
        return config


class ResourceManager:
    """Manager for handling resource constraints on mobile devices"""
    
    def __init__(self, limits: Dict[str, Any]):
        self.limits = limits
        self.logger = logging.getLogger(__name__)
        self.active_operations = 0
        self.max_concurrent = limits.get('concurrent_sessions', 1)
        
    async def acquire_resource(self, operation_type: str = "general") -> bool:
        """Acquire resource for operation"""
        if self.active_operations >= self.max_concurrent:
            self.logger.warning(f"Resource limit reached: {self.active_operations}/{self.max_concurrent}")
            return False
        
        self.active_operations += 1
        self.logger.debug(f"Acquired resource for {operation_type}, active: {self.active_operations}")
        return True
    
    def release_resource(self, operation_type: str = "general"):
        """Release resource after operation"""
        self.active_operations = max(0, self.active_operations - 1)
        self.logger.debug(f"Released resource from {operation_type}, active: {self.active_operations}")
    
    def get_timeout_multiplier(self) -> float:
        """Get timeout multiplier for current resource constraints"""
        return self.limits.get('timeout_multiplier', 1.0)
    
    def is_battery_saving_mode(self) -> bool:
        """Check if battery saving mode should be enabled"""
        return self.limits.get('battery_saving', False)


# Utility functions
def is_termux_environment() -> bool:
    """Quick check if running in Termux"""
    return (
        os.path.exists('/data/data/com.termux') or
        os.environ.get('TERMUX_VERSION') is not None
    )


def get_mobile_config() -> Dict[str, Any]:
    """Get mobile-optimized configuration"""
    optimizer = MobileOptimizer()
    return optimizer.get_optimized_config()


def setup_mobile_logging():
    """Setup logging optimized for mobile devices"""
    import logging
    
    # Create mobile-optimized log format
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # Console handler with reduced output
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # File handler for important logs only
    if is_termux_environment():
        log_file = Path('/data/data/com.termux/files/usr/tmp/agent.log')
    else:
        log_file = Path('logs/agent.log')
    
    log_file.parent.mkdir(exist_ok=True)
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.WARNING)
    file_handler.setFormatter(formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.WARNING)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    return root_logger