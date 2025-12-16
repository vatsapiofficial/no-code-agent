"""
Task Planner Agent - Breaks down complex tasks into manageable steps
"""

import asyncio
from typing import Dict, List, Any, Optional
import logging

from ..core.base_agent import BaseAgent
from ..utils.ai_client import AIClient
from ..utils.logger import get_logger


class TaskPlanner(BaseAgent):
    """Agent responsible for creating detailed plans for complex tasks"""
    
    def __init__(self, config: Dict[str, Any], settings):
        super().__init__(config, settings)
        self.logger = get_logger(__name__)
        self.ai_client = AIClient(settings)
        self.max_iterations = config.get('max_iterations', 10)
    
    async def initialize(self):
        """Initialize the task planner"""
        self.logger.info("Initializing Task Planner Agent")
        await self.ai_client.initialize()
        self.logger.info("Task Planner Agent initialized")
    
    async def create_plan(self, task_description: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create a detailed plan for the given task"""
        self.log_action("creating_plan", f"Task: {task_description[:100]}...")
        
        try:
            # Create initial plan structure
            plan = {
                'task_description': task_description,
                'context': context or {},
                'steps': [],
                'estimated_duration': 0,
                'complexity_score': 0,
                'created_at': self._get_timestamp(),
                'status': 'planning'
            }
            
            # Generate plan steps using AI
            plan_steps = await self._generate_plan_steps(task_description, context)
            plan['steps'] = plan_steps
            
            # Analyze plan complexity
            complexity = await self._analyze_complexity(plan_steps)
            plan['complexity_score'] = complexity['score']
            plan['estimated_duration'] = complexity['duration']
            
            # Validate plan
            validation = await self._validate_plan(plan)
            plan['validation'] = validation
            
            if not validation['is_valid']:
                # Refine plan if needed
                plan = await self._refine_plan(plan, validation['issues'])
            
            plan['status'] = 'ready'
            self.log_action("plan_created", f"Created plan with {len(plan_steps)} steps")
            
            return plan
            
        except Exception as e:
            error_info = self.handle_error(e, "create_plan")
            raise RuntimeError(f"Failed to create plan: {error_info}")
    
    async def _generate_plan_steps(self, task_description: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate detailed steps for the task using AI"""
        
        prompt = f"""
        You are a task planning expert. Create a detailed, actionable plan for the following task:
        
        Task: {task_description}
        
        Context: {context}
        
        Please break this down into 3-8 specific, actionable steps. Each step should include:
        1. A clear, specific action description
        2. Expected outcomes
        3. Required resources or dependencies
        4. Estimated time required
        
        Format your response as a JSON array of step objects with this structure:
        {{
            "step_number": 1,
            "title": "Brief step title",
            "description": "Detailed description of what to do",
            "expected_outcome": "What should be achieved",
            "resources_needed": ["resource1", "resource2"],
            "estimated_time": "time estimate",
            "dependencies": ["step numbers this depends on"],
            "complexity": "low|medium|high"
        }}
        """
        
        response = await self.ai_client.chat_completion(prompt)
        
        try:
            # Parse AI response to extract steps
            steps = self._parse_plan_response(response)
            return steps
        except Exception as e:
            self.logger.error(f"Failed to parse plan response: {e}")
            # Return a basic fallback plan
            return self._create_fallback_plan(task_description)
    
    def _parse_plan_response(self, response: str) -> List[Dict[str, Any]]:
        """Parse the AI response to extract plan steps"""
        import json
        
        # Try to extract JSON from the response
        try:
            # Look for JSON array in the response
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                steps = json.loads(json_str)
                return steps
        except Exception as e:
            self.logger.error(f"JSON parsing failed: {e}")
        
        # Fallback: try to parse the entire response as JSON
        try:
            return json.loads(response)
        except Exception as e:
            self.logger.error(f"Full response parsing failed: {e}")
        
        # If all parsing fails, create basic steps manually
        return self._create_fallback_plan_from_text(response)
    
    def _create_fallback_plan(self, task_description: str) -> List[Dict[str, Any]]:
        """Create a basic fallback plan"""
        return [
            {
                "step_number": 1,
                "title": "Analyze Task Requirements",
                "description": f"Analyze the task: {task_description}",
                "expected_outcome": "Clear understanding of requirements",
                "resources_needed": ["analysis_tools"],
                "estimated_time": "30 minutes",
                "dependencies": [],
                "complexity": "low"
            },
            {
                "step_number": 2,
                "title": "Execute Core Task",
                "description": f"Execute the main task: {task_description}",
                "expected_outcome": "Task completion",
                "resources_needed": ["execution_tools"],
                "estimated_time": "2 hours",
                "dependencies": [1],
                "complexity": "medium"
            },
            {
                "step_number": 3,
                "title": "Validate and Review",
                "description": "Validate results and review output",
                "expected_outcome": "Verified and reviewed output",
                "resources_needed": ["validation_tools"],
                "estimated_time": "30 minutes",
                "dependencies": [2],
                "complexity": "low"
            }
        ]
    
    def _create_fallback_plan_from_text(self, response: str) -> List[Dict[str, Any]]:
        """Create a plan from text response"""
        # Extract potential step information from text
        lines = response.split('\n')
        step_number = 1
        steps = []
        
        for line in lines:
            line = line.strip()
            if line and ('step' in line.lower() or any(keyword in line.lower() for keyword in ['first', 'next', 'then', 'finally'])):
                steps.append({
                    "step_number": step_number,
                    "title": f"Step {step_number}",
                    "description": line,
                    "expected_outcome": "Task progress",
                    "resources_needed": ["general_tools"],
                    "estimated_time": "1 hour",
                    "dependencies": [step_number - 1] if step_number > 1 else [],
                    "complexity": "medium"
                })
                step_number += 1
        
        return steps if steps else self._create_fallback_plan("Task from text")
    
    async def _analyze_complexity(self, steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze the complexity of the plan"""
        total_steps = len(steps)
        high_complexity_steps = sum(1 for step in steps if step.get('complexity') == 'high')
        
        # Calculate complexity score (0-100)
        complexity_score = min(100, (total_steps * 10) + (high_complexity_steps * 20))
        
        # Estimate duration (in minutes)
        time_estimates = {
            'low': 30,
            'medium': 60,
            'high': 120
        }
        
        total_time = sum(
            time_estimates.get(step.get('complexity', 'medium'), 60)
            for step in steps
        )
        
        return {
            'score': complexity_score,
            'duration': total_time,
            'step_count': total_steps,
            'high_complexity_steps': high_complexity_steps
        }
    
    async def _validate_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Validate the created plan"""
        steps = plan.get('steps', [])
        issues = []
        
        # Check if plan has steps
        if not steps:
            issues.append("Plan has no steps")
        
        # Check for proper step numbering
        step_numbers = [step.get('step_number') for step in steps]
        if step_numbers != sorted(step_numbers):
            issues.append("Steps are not properly numbered")
        
        # Check for dependencies
        for step in steps:
            dependencies = step.get('dependencies', [])
            if any(dep >= step.get('step_number', 0) for dep in dependencies):
                issues.append(f"Step {step.get('step_number')} has invalid dependencies")
        
        # Check for realistic time estimates
        total_time = plan.get('estimated_duration', 0)
        if total_time > 480:  # 8 hours
            issues.append("Plan duration seems too long")
        
        return {
            'is_valid': len(issues) == 0,
            'issues': issues,
            'warnings': []  # Can add warnings for suboptimal plans
        }
    
    async def _refine_plan(self, plan: Dict[str, Any], issues: List[str]) -> Dict[str, Any]:
        """Refine the plan based on validation issues"""
        self.log_action("refining_plan", f"Addressing {len(issues)} issues")
        
        # For now, just log the issues
        # In a more sophisticated implementation, we could use AI to refine the plan
        for issue in issues:
            self.logger.warning(f"Plan issue: {issue}")
        
        return plan
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    async def shutdown(self):
        """Shutdown the task planner"""
        await self.ai_client.shutdown()
        await super().shutdown()