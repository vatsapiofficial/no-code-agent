"""
Agent Coordinator - Manages multiple agents and coordinates their activities
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from .base_agent import BaseAgent
from .task_planner import TaskPlanner
from .task_executor import TaskExecutor
from ..utils.logger import get_logger
from ..utils.github_integration import GitHubIntegration


class AgentCoordinator:
    """Coordinates multiple agents to work together on complex tasks"""
    
    def __init__(self, settings):
        self.settings = settings
        self.logger = get_logger(__name__)
        self.agents: Dict[str, BaseAgent] = {}
        self.active_tasks: Dict[str, Any] = {}
        self.task_history: List[Dict[str, Any]] = []
        self.github_integration: Optional[GitHubIntegration] = None
    
    async def start(self):
        """Initialize and start the agent coordinator"""
        self.logger.info("Starting Agent Coordinator")
        
        # Initialize core agents
        await self._initialize_agents()
        
        # Initialize GitHub integration if configured
        await self._initialize_github_integration()
        
        self.logger.info("Agent Coordinator started successfully")
    
    async def _initialize_agents(self):
        """Initialize all required agents"""
        try:
            # Initialize Task Planner
            planner_config = self.settings.get('agents.planner', {})
            self.agents['planner'] = TaskPlanner(planner_config, self.settings)
            
            # Initialize Task Executor
            executor_config = self.settings.get('agents.executor', {})
            self.agents['executor'] = TaskExecutor(executor_config, self.settings)
            
            # Initialize GitHub MCP Agent if configured
            github_config = self.settings.get('github', {})
            if github_config.get('enabled', False):
                from ..agents.github_mcp_agent import GitHubMCPAgent
                self.agents['github'] = GitHubMCPAgent(github_config, self.settings)
            
            # Initialize Browser Automation Agent if configured
            browser_config = self.settings.get('browser_automation', {})
            if browser_config.get('enabled', False):
                from ..agents.browser_automation_agent import BrowserAutomationAgent
                self.agents['browser'] = BrowserAutomationAgent(browser_config, self.settings)
            
            self.logger.info(f"Initialized {len(self.agents)} agents")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize agents: {e}")
            raise
    
    async def _initialize_github_integration(self):
        """Initialize GitHub integration utilities"""
        try:
            github_config = self.settings.get('github', {})
            if github_config.get('enabled', False):
                self.github_integration = GitHubIntegration(self)
                await self.github_integration.initialize(github_config)
                self.logger.info("GitHub integration initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize GitHub integration: {e}")
            # Don't raise - GitHub integration is optional
    
    async def process_task(self, task_description: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a complex task using multiple agents"""
        task_id = self._generate_task_id()
        self.logger.info(f"Processing task {task_id}: {task_description[:100]}...")
        
        try:
            # Add to active tasks
            self.active_tasks[task_id] = {
                'id': task_id,
                'description': task_description,
                'context': context or {},
                'status': 'planning',
                'start_time': datetime.now(),
                'steps': []
            }
            
            # Step 1: Plan the task
            plan = await self._create_task_plan(task_id, task_description, context)
            
            # Step 2: Execute the plan
            result = await self._execute_task_plan(task_id, plan)
            
            # Step 3: Update task status
            self.active_tasks[task_id]['status'] = 'completed'
            self.active_tasks[task_id]['end_time'] = datetime.now()
            self.active_tasks[task_id]['result'] = result
            
            # Add to history
            self.task_history.append(self.active_tasks[task_id].copy())
            
            self.logger.info(f"Task {task_id} completed successfully")
            return result
            
        except Exception as e:
            self.logger.error(f"Task {task_id} failed: {e}")
            self.active_tasks[task_id]['status'] = 'failed'
            self.active_tasks[task_id]['error'] = str(e)
            raise
        
        finally:
            # Clean up active task
            if task_id in self.active_tasks:
                del self.active_tasks[task_id]
    
    async def _create_task_plan(self, task_id: str, description: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Create a plan for the task using the planner agent"""
        self.logger.info(f"Creating plan for task {task_id}")
        
        planner = self.agents.get('planner')
        if not planner:
            raise RuntimeError("Task planner not available")
        
        plan = await planner.create_plan(description, context)
        
        # Update task steps
        self.active_tasks[task_id]['steps'] = plan.get('steps', [])
        self.active_tasks[task_id]['status'] = 'executing'
        
        return plan
    
    async def _execute_task_plan(self, task_id: str, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the task plan using the executor agent"""
        self.logger.info(f"Executing plan for task {task_id}")
        
        executor = self.agents.get('executor')
        if not executor:
            raise RuntimeError("Task executor not available")
        
        result = await executor.execute_plan(plan, self.active_tasks[task_id]['context'])
        
        return result
    
    def _generate_task_id(self) -> str:
        """Generate a unique task ID"""
        import uuid
        return str(uuid.uuid4())[:8]
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get the status of a specific task"""
        return self.active_tasks.get(task_id)
    
    def get_active_tasks(self) -> Dict[str, Any]:
        """Get all active tasks"""
        return self.active_tasks.copy()
    
    def get_task_history(self) -> List[Dict[str, Any]]:
        """Get task execution history"""
        return self.task_history.copy()
    
    def get_github_integration(self) -> Optional[GitHubIntegration]:
        """Get GitHub integration instance"""
        return self.github_integration
    
    def is_github_enabled(self) -> bool:
        """Check if GitHub integration is enabled"""
        return self.github_integration is not None
    
    async def shutdown(self):
        """Shutdown the agent coordinator"""
        self.logger.info("Shutting down Agent Coordinator")
        
        # Shutdown all agents
        for agent in self.agents.values():
            if hasattr(agent, 'shutdown'):
                await agent.shutdown()
        
        self.logger.info("Agent Coordinator shutdown complete")