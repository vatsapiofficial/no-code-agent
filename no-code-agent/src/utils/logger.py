"""
Logging utilities for the No-Code Agent System
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional


def get_logger(name: str, log_level: str = "INFO", log_file: Optional[str] = None) -> logging.Logger:
    """
    Get a configured logger instance
    
    Args:
        name: Logger name (typically __name__)
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional log file path
    
    Returns:
        Configured logger instance
    """
    
    # Create logger
    logger = logging.getLogger(name)
    
    # Set level
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Use rotating file handler to prevent large log files
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


class AgentLogger:
    """Enhanced logger for agents with additional features"""
    
    def __init__(self, agent_name: str, log_level: str = "INFO", log_dir: str = "logs"):
        self.agent_name = agent_name
        self.logger = get_logger(
            f"agent.{agent_name}",
            log_level,
            f"{log_dir}/{agent_name}.log"
        )
        
        # Performance tracking
        self.action_times = {}
    
    def log_action(self, action: str, details: str = "", level: str = "INFO"):
        """Log an agent action"""
        message = f"{action}"
        if details:
            message += f": {details}"
        
        getattr(self.logger, level.lower())(message)
    
    def log_task_start(self, task_id: str, task_description: str):
        """Log task start"""
        self.log_action("task_start", f"Task {task_id}: {task_description[:100]}")
    
    def log_task_complete(self, task_id: str, result_summary: str):
        """Log task completion"""
        self.log_action("task_complete", f"Task {task_id}: {result_summary}")
    
    def log_error(self, error: Exception, context: str = ""):
        """Log an error with context"""
        message = f"Error in {context}: {str(error)}"
        self.logger.error(message, exc_info=True)
    
    def log_performance(self, action: str, duration: float):
        """Log performance metrics"""
        self.log_action("performance", f"{action} took {duration:.2f}s", "DEBUG")
    
    def start_timer(self, action: str):
        """Start timing an action"""
        import time
        self.action_times[action] = time.time()
    
    def end_timer(self, action: str) -> float:
        """End timing an action and log the result"""
        import time
        if action in self.action_times:
            duration = time.time() - self.action_times[action]
            self.log_performance(action, duration)
            del self.action_times[action]
            return duration
        return 0.0


# Convenience function for getting agent-specific loggers
def get_agent_logger(agent_name: str, log_level: str = "INFO") -> AgentLogger:
    """Get a logger specifically configured for an agent"""
    return AgentLogger(agent_name, log_level)