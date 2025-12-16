"""
Base Agent class that all specialized agents inherit from
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime


class BaseAgent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, config: Dict[str, Any], settings):
        self.config = config
        self.settings = settings
        self.logger = logging.getLogger(f"{self.__class__.__name__}")
        self.is_running = False
        self.agent_id = self._generate_agent_id()
    
    def _generate_agent_id(self) -> str:
        """Generate a unique agent ID"""
        import uuid
        return f"{self.__class__.__name__.lower()}_{str(uuid.uuid4())[:8]}"
    
    @abstractmethod
    async def initialize(self):
        """Initialize the agent"""
        pass
    
    @abstractmethod
    async def process(self, input_data: Any) -> Any:
        """Process input data and return results"""
        pass
    
    async def start(self):
        """Start the agent"""
        if not self.is_running:
            await self.initialize()
            self.is_running = True
            self.logger.info(f"Agent {self.agent_id} started")
    
    async def stop(self):
        """Stop the agent"""
        if self.is_running:
            self.is_running = False
            self.logger.info(f"Agent {self.agent_id} stopped")
    
    async def shutdown(self):
        """Shutdown the agent gracefully"""
        await self.stop()
        self.logger.info(f"Agent {self.agent_id} shutdown complete")
    
    def get_status(self) -> Dict[str, Any]:
        """Get the current status of the agent"""
        return {
            'agent_id': self.agent_id,
            'agent_type': self.__class__.__name__,
            'is_running': self.is_running,
            'config': self.config
        }
    
    def log_action(self, action: str, details: str = ""):
        """Log an action performed by the agent"""
        self.logger.info(f"Agent {self.agent_id}: {action} - {details}")
    
    def handle_error(self, error: Exception, context: str = ""):
        """Handle errors in a standardized way"""
        self.logger.error(f"Agent {self.agent_id} error in {context}: {error}")
        return {
            'error': str(error),
            'context': context,
            'agent_id': self.agent_id,
            'timestamp': datetime.now().isoformat()
        }