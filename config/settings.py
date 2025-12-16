"""
Configuration management for the No-Code Agent System
"""

import yaml
from pathlib import Path
from typing import Dict, Any


class Settings:
    """Configuration settings for the agent system"""
    
    def __init__(self, config_path: str = "config/settings.yaml"):
        self.config_path = config_path
        self._load_config()
    
    def _load_config(self):
        """Load configuration from YAML file"""
        config_file = Path(self.config_path)
        
        if config_file.exists():
            with open(config_file, 'r') as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = self._default_config()
            self._save_config()
    
    def _default_config(self) -> Dict[str, Any]:
        """Default configuration"""
        return {
            'api_keys': {
                'codestral': '',
                'github': ''
            },
            'agents': {
                'planner': {
                    'type': 'task_planner',
                    'model': 'codestral',
                    'max_iterations': 10
                },
                'executor': {
                    'type': 'task_executor',
                    'model': 'codestral',
                    'timeout': 300
                },
                'coordinator': {
                    'type': 'agent_coordinator',
                    'max_agents': 5
                }
            },
            'logging': {
                'level': 'INFO',
                'file': 'logs/agent.log'
            },
            'storage': {
                'data_dir': 'data',
                'temp_dir': 'temp',
                'backup_enabled': True
            }
        }
    
    def _save_config(self):
        """Save configuration to file"""
        Path(self.config_path).parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            yaml.dump(self.config, f, default_flow_style=False)
    
    def get(self, key: str, default=None):
        """Get configuration value using dot notation"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Set configuration value using dot notation"""
        keys = key.split('.')
        config = self.config
        
        # Navigate to the parent of the target key
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the value
        config[keys[-1]] = value
        
        # Save to file
        self._save_config()
    
    def get_api_key(self, service: str) -> str:
        """Get API key for a specific service"""
        return self.get(f'api_keys.{service}', '')
    
    def set_api_key(self, service: str, key: str):
        """Set API key for a specific service"""
        self.set(f'api_keys.{service}', key)