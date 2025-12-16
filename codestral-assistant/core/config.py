"""
Core configuration management for Codestral Assistant.
"""

import os
import yaml
from pathlib import Path
from typing import Optional, Dict, Any


class Config:
    """Configuration management for Codestral Assistant."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "codestral-latest",
        base_url: str = "https://api.mistral.ai/v1",
        termux_mode: bool = False,
        verbose: bool = False,
        config_file: Optional[str] = None
    ):
        self.api_key = api_key or os.getenv("CODESTRAL_API_KEY")
        self.model = model or os.getenv("CODESTRAL_MODEL", "codestral-latest")
        self.base_url = base_url or os.getenv("CODESTRAL_BASE_URL", "https://api.mistral.ai/v1")
        self.termux_mode = termux_mode or os.getenv("TERMUX_MODE", "").lower() in ("true", "1", "yes")
        self.verbose = verbose
        self.config_file = config_file
        
        # Load configuration from file if provided
        if self.config_file and Path(self.config_file).exists():
            self._load_from_file(self.config_file)
        else:
            self._load_default_config()
    
    def _load_default_config(self):
        """Load default configuration."""
        self.defaults = {
            "api": {
                "timeout": 30,
                "max_retries": 3,
                "rate_limit": 10  # requests per minute
            },
            "analysis": {
                "max_file_size": 10 * 1024 * 1024,  # 10MB
                "include_patterns": ["*.py", "*.js", "*.ts", "*.java", "*.cpp", "*.c", "*.h"],
                "exclude_patterns": ["*.pyc", "__pycache__", ".git", "node_modules", ".venv"]
            },
            "search": {
                "max_results": 50,
                "context_lines": 3
            },
            "refactor": {
                "create_backup": True,
                "backup_extension": ".backup"
            },
            "termux": {
                "memory_limit": 512,  # MB
                "cache_size": 100,    # MB
                "low_memory_mode": True,
                "compact_output": True
            }
        }
    
    def _load_from_file(self, config_file: str):
        """Load configuration from YAML file."""
        try:
            with open(config_file, 'r') as f:
                file_config = yaml.safe_load(f)
            
            # Merge with defaults
            self.defaults = {**self.defaults, **file_config}
            
            # Override with environment variables
            if 'api_key' not in file_config and self.api_key:
                pass  # Use environment variable
                
        except Exception as e:
            print(f"Warning: Could not load config file {config_file}: {e}")
            self._load_default_config()
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation."""
        keys = key.split('.')
        value = self.defaults
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Set configuration value using dot notation."""
        keys = key.split('.')
        config = self.defaults
        
        # Navigate to the parent dictionary
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the value
        config[keys[-1]] = value
    
    def save_to_file(self, config_file: str):
        """Save current configuration to file."""
        with open(config_file, 'w') as f:
            yaml.dump(self.defaults, f, default_flow_style=False, indent=2)
    
    def validate(self) -> bool:
        """Validate configuration."""
        if not self.api_key:
            print("❌ CODESTRAL_API_KEY not set. Please set it via environment variable or --api-key flag.")
            return False
        
        if not self.api_key.startswith(('mistral-', 'codestral-')):
            print("⚠️  Warning: API key format looks unusual. Make sure you're using a Mistral API key.")
        
        return True
    
    def __str__(self) -> str:
        """String representation of configuration."""
        safe_key = self.api_key[:8] + "..." if self.api_key else "Not set"
        return f"""
Codestral Assistant Configuration:
  API Key: {safe_key}
  Model: {self.model}
  Base URL: {self.base_url}
  Termux Mode: {self.termux_mode}
  Verbose: {self.verbose}
  Config File: {self.config_file or 'None'}
        """