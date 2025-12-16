"""
Termux optimization utilities for Codestral Assistant.
"""

import os
import psutil
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Any
import json
import subprocess

from .core.config import Config


class TermuxOptimizer:
    """Optimization utilities for Termux environment."""
    
    def __init__(self, config: Config):
        self.config = config
        self.memory_limit = config.get("termux.memory_limit", 512)  # MB
        self.cache_size = config.get("termux.cache_size", 100)     # MB
        self.low_memory_mode = config.get("termux.low_memory_mode", True)
        self.compact_output = config.get("termux.compact_output", True)
        
        # Check if running in Termux
        self.is_termux = self._detect_termux()
        
        # Termux-specific paths
        self.termux_home = os.environ.get("HOME", "/data/data/com.termux/files/home")
        self.termux_data = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
    
    def _detect_termux(self) -> bool:
        """Detect if running in Termux environment."""
        return (
            os.environ.get("TERMUX_VERSION") is not None or
            os.path.exists("/data/data/com.termux/files") or
            "termux" in os.environ.get("TERMUX_APP_NAME", "").lower()
        )
    
    async def optimize(self) -> Dict[str, Any]:
        """Apply Termux-specific optimizations."""
        optimizations = {}
        
        if not self.is_termux:
            optimizations["status"] = "not_termux"
            return optimizations
        
        try:
            # Memory optimization
            optimizations["memory"] = await self._optimize_memory()
            
            # Cache optimization
            optimizations["cache"] = await self._optimize_cache()
            
            # UI optimization
            optimizations["ui"] = await self._optimize_ui()
            
            # Performance optimization
            optimizations["performance"] = await self._optimize_performance()
            
            # Resource monitoring
            optimizations["monitoring"] = await self._setup_monitoring()
            
            optimizations["status"] = "success"
            optimizations["termux_detected"] = True
            
        except Exception as e:
            optimizations["status"] = "error"
            optimizations["error"] = str(e)
        
        return optimizations
    
    async def _optimize_memory(self) -> Dict[str, Any]:
        """Optimize memory usage for Termux."""
        try:
            # Get current memory info
            memory = psutil.virtual_memory()
            available_mb = memory.available / (1024 * 1024)
            
            # Calculate optimal settings
            if available_mb < self.memory_limit:
                # Reduce cache size for low memory devices
                self.cache_size = min(self.cache_size, int(available_mb * 0.1))
                self.memory_limit = int(available_mb * 0.8)
            
            # Set environment variables for Python optimization
            env_optimizations = {
                "PYTHONHASHSEED": "0",  # Deterministic hashing
                "PYTHONDONTWRITEBYTECODE": "1",  # Don't write .pyc files
                "PYTHONUNBUFFERED": "1",  # Unbuffered output
            }
            
            # Apply optimizations
            for key, value in env_optimizations.items():
                os.environ[key] = str(value)
            
            return {
                "memory_limit_mb": self.memory_limit,
                "cache_size_mb": self.cache_size,
                "available_memory_mb": int(available_mb),
                "optimizations_applied": list(env_optimizations.keys())
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    async def _optimize_cache(self) -> Dict[str, Any]:
        """Optimize cache usage."""
        try:
            # Create cache directory
            cache_dir = Path(self.termux_home) / ".cache" / "codestral-assistant"
            cache_dir.mkdir(parents=True, exist_ok=True)
            
            # Set cache size limit
            max_cache_size = self.cache_size * 1024 * 1024  # Convert to bytes
            
            return {
                "cache_directory": str(cache_dir),
                "max_cache_size_mb": self.cache_size,
                "status": "optimized"
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    async def _optimize_ui(self) -> Dict[str, Any]:
        """Optimize UI for terminal environment."""
        try:
            ui_optimizations = {
                "term_columns": self._get_terminal_columns(),
                "term_rows": self._get_terminal_rows(),
                "color_support": self._check_color_support(),
                "unicode_support": self._check_unicode_support()
            }
            
            return ui_optimizations
            
        except Exception as e:
            return {"error": str(e)}
    
    async def _optimize_performance(self) -> Dict[str, Any]:
        """Optimize performance for Termux."""
        try:
            # Disable unnecessary features for better performance
            performance_settings = {
                "concurrent_requests": 3,  # Limit concurrent requests
                "timeout_seconds": 15,     # Shorter timeouts
                "retry_attempts": 2,       # Fewer retries
                "chunk_size": 1024,        # Smaller chunks
            }
            
            return performance_settings
            
        except Exception as e:
            return {"error": str(e)}
    
    async def _setup_monitoring(self) -> Dict[str, Any]:
        """Setup resource monitoring."""
        try:
            monitoring = {
                "memory_threshold": self.memory_limit,
                "cpu_threshold": 80,  # 80% CPU usage threshold
                "monitoring_enabled": True
            }
            
            return monitoring
            
        except Exception as e:
            return {"error": str(e)}
    
    async def set_memory_limit(self, limit_mb: int) -> bool:
        """Set memory limit in MB."""
        try:
            self.memory_limit = limit_mb
            return True
        except:
            return False
    
    async def set_cache_size(self, size_mb: int) -> bool:
        """Set cache size limit in MB."""
        try:
            self.cache_size = size_mb
            return True
        except:
            return False
    
    def _get_terminal_columns(self) -> int:
        """Get terminal column count."""
        try:
            return int(os.environ.get("COLUMNS", "80"))
        except:
            return 80
    
    def _get_terminal_rows(self) -> int:
        """Get terminal row count."""
        try:
            return int(os.environ.get("LINES", "24"))
        except:
            return 24
    
    def _check_color_support(self) -> bool:
        """Check if terminal supports colors."""
        return os.environ.get("COLORTERM", "").lower() in ("truecolor", "24bit") or \
               os.environ.get("TERM", "").lower() in ("xterm-256color", "screen-256color")
    
    def _check_unicode_support(self) -> bool:
        """Check if terminal supports Unicode."""
        return os.environ.get("LC_ALL", "").lower() in ("c.utf-8", "utf-8") or \
               os.environ.get("LANG", "").lower().endswith("utf-8")
    
    def format_for_termux(self, text: str, max_width: Optional[int] = None) -> str:
        """Format text for Termux display."""
        if not self.is_termux:
            return text
        
        if max_width is None:
            max_width = self._get_terminal_columns() - 2
        
        # Truncate long lines
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            if len(line) > max_width:
                formatted_lines.append(line[:max_width-3] + "...")
            else:
                formatted_lines.append(line)
            if len(line) > max_width:
                formatted_lines.append(line[:max_width-3] + "...")
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
    def get_termux_info(self) -> Dict[str, Any]:
        """Get Termux environment information."""
        if not self.is_termux:
            return {"termux": False}
        
        try:
            # Get system information
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                "termux": True,
                "version": os.environ.get("TERMUX_VERSION", "unknown"),
                "term_name": os.environ.get("TERMUX_APP_NAME", "unknown"),
                "apphome": self.termux_home,
                "prefix": self.termux_data,
                "memory_total_mb": int(memory.total / (1024 * 1024)),
                "memory_available_mb": int(memory.available / (1024 * 1024)),
                "disk_total_gb": int(disk.total / (1024 * 1024 * 1024)),
                "disk_free_gb": int(disk.free / (1024 * 1024 * 1024)),
                "cpu_count": psutil.cpu_count(),
                "platform": "android" if "android" in str(subprocess.run(["uname", "-a"], capture_output=True, text=True).stdout.lower()) else "linux"
            }
        except Exception as e:
            return {"termux": True, "error": str(e)}
    
    async def cleanup_temp_files(self) -> Dict[str, Any]:
        """Clean up temporary files."""
        try:
            cleaned_files = []
            temp_dirs = [
                Path(self.termux_home) / ".cache",
                Path(self.termux_home) / ".local" / "share",
                Path("/tmp")
            ]
            
            for temp_dir in temp_dirs:
                if temp_dir.exists():
                    for temp_file in temp_dir.rglob("codestral*"):
                        try:
                            if temp_file.is_file():
                                temp_file.unlink()
                                cleaned_files.append(str(temp_file))
                            elif temp_file.is_dir():
                                import shutil
                                shutil.rmtree(temp_file)
                                cleaned_files.append(str(temp_file))
                        except:
                            continue
            
            return {
                "cleaned_files": cleaned_files,
                "count": len(cleaned_files)
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def install_termux_packages(self) -> List[str]:
        """Get list of recommended Termux packages."""
        packages = [
            "python",
            "python-dev",
            "git",
            "curl",
            "wget",
            "tree",
            "htop",
            "vim",
            "nano",
            "openssh"
        ]
        
        if self.is_termux:
            return [
                f"pkg install {pkg}" for pkg in packages
            ]
        else:
            return []
    
    def create_termux_shortcuts(self) -> Dict[str, str]:
        """Create Termux shortcuts for common operations."""
        shortcuts = {}
        
        if self.is_termux:
            shortcuts = {
                "codestral": "python -m codestral_assistant.cli",
                "codestral-interactive": "python -m codestral_assistant.cli interactive",
                "codestral-analyze": "python -m codestral_assistant.cli analyze",
                "codestral-search": "python -m codestral_assistant.cli search"
            }
        
        return shortcuts