"""
Main application entry point for the No-Code Agent System
"""

import asyncio
import logging
from pathlib import Path

from src.core.agent_coordinator import AgentCoordinator
from src.core.task_manager import TaskManager
from config.settings import Settings


async def main():
    """Main application entry point"""
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/agent.log'),
            logging.StreamHandler()
        ]
    )
    
    # Load configuration
    settings = Settings()
    
    # Initialize core components
    task_manager = TaskManager(settings)
    agent_coordinator = AgentCoordinator(settings)
    
    # Start the agent system
    await agent_coordinator.start()
    
    logging.info("No-Code Agent System started successfully")


if __name__ == "__main__":
    # Create necessary directories
    Path("logs").mkdir(exist_ok=True)
    Path("data").mkdir(exist_ok=True)
    Path("temp").mkdir(exist_ok=True)
    
    # Run the application
    asyncio.run(main())