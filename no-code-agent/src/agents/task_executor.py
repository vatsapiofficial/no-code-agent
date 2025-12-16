"""
Task Executor Agent - Executes planned tasks step by step
"""

import asyncio
from typing import Dict, List, Any, Optional
import logging
import time

from ..core.base_agent import BaseAgent
from ..utils.ai_client import AIClient
from ..utils.logger import get_logger


class TaskExecutor(BaseAgent):
    """Agent responsible for executing planned tasks step by step"""
    
    def __init__(self, config: Dict[str, Any], settings):
        super().__init__(config, settings)
        self.logger = get_logger(__name__)
        self.ai_client = AIClient(settings)
        self.timeout = config.get('timeout', 300)  # 5 minutes default
        self.execution_history: List[Dict[str, Any]] = []
    
    async def initialize(self):
        """Initialize the task executor"""
        self.logger.info("Initializing Task Executor Agent")
        await self.ai_client.initialize()
        self.logger.info("Task Executor Agent initialized")
    
    async def execute_plan(self, plan: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute a task plan step by step"""
        self.log_action("executing_plan", f"Plan with {len(plan.get('steps', []))} steps")
        
        execution_result = {
            'plan_id': plan.get('id', 'unknown'),
            'task_description': plan.get('task_description', ''),
            'start_time': self._get_timestamp(),
            'steps_executed': [],
            'steps_failed': [],
            'final_result': None,
            'execution_summary': {},
            'status': 'running'
        }
        
        try:
            steps = plan.get('steps', [])
            
            for step in steps:
                step_result = await self._execute_step(step, context or {})
                
                if step_result['status'] == 'success':
                    execution_result['steps_executed'].append(step_result)
                    self.log_action("step_completed", f"Step {step.get('step_number')}: {step.get('title')}")
                else:
                    execution_result['steps_failed'].append(step_result)
                    self.logger.error(f"Step {step.get('step_number')} failed: {step_result.get('error')}")
                    
                    # Decide whether to continue or stop
                    if step_result.get('critical', False):
                        break
            
            # Compile final results
            execution_result['final_result'] = await self._compile_results(execution_result, context)
            execution_result['execution_summary'] = self._create_execution_summary(execution_result)
            execution_result['status'] = 'completed'
            execution_result['end_time'] = self._get_timestamp()
            
            # Store in execution history
            self.execution_history.append(execution_result.copy())
            
            self.log_action("plan_completed", f"Executed {len(execution_result['steps_executed'])} steps successfully")
            
            return execution_result
            
        except Exception as e:
            error_info = self.handle_error(e, "execute_plan")
            execution_result['status'] = 'failed'
            execution_result['error'] = error_info
            execution_result['end_time'] = self._get_timestamp()
            raise
    
    async def _execute_step(self, step: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single step"""
        step_number = step.get('step_number', 0)
        step_title = step.get('title', f'Step {step_number}')
        
        self.logger.info(f"Executing step {step_number}: {step_title}")
        
        step_result = {
            'step_number': step_number,
            'title': step_title,
            'description': step.get('description', ''),
            'status': 'running',
            'start_time': self._get_timestamp(),
            'output': None,
            'error': None
        }
        
        try:
            # Check dependencies
            dependencies = step.get('dependencies', [])
            if dependencies:
                dependency_status = await self._check_dependencies(dependencies)
                if not dependency_status['all_satisfied']:
                    raise RuntimeError(f"Dependencies not satisfied: {dependency_status['failed_deps']}")
            
            # Execute the step based on its type and description
            output = await self._perform_step_action(step, context)
            
            step_result['output'] = output
            step_result['status'] = 'success'
            step_result['end_time'] = self._get_timestamp()
            
        except Exception as e:
            step_result['error'] = str(e)
            step_result['status'] = 'failed'
            step_result['end_time'] = self._get_timestamp()
            self.logger.error(f"Step {step_number} failed: {e}")
        
        return step_result
    
    async def _check_dependencies(self, dependencies: List[int]) -> Dict[str, Any]:
        """Check if step dependencies are satisfied"""
        # For now, assume dependencies are satisfied if they exist
        # In a more sophisticated implementation, we would track step completion status
        return {
            'all_satisfied': True,
            'failed_deps': []
        }
    
    async def _perform_step_action(self, step: Dict[str, Any], context: Dict[str, Any]) -> Any:
        """Perform the actual action for a step"""
        description = step.get('description', '').lower()
        complexity = step.get('complexity', 'medium')
        
        # Determine action type based on description
        if any(keyword in description for keyword in ['analyze', 'review', 'examine']):
            return await self._perform_analysis_step(step, context)
        elif any(keyword in description for keyword in ['create', 'generate', 'build']):
            return await self._perform_creation_step(step, context)
        elif any(keyword in description for keyword in ['search', 'find', 'lookup']):
            return await self._perform_search_step(step, context)
        elif any(keyword in description for keyword in ['execute', 'run', 'perform']):
            return await self._perform_execution_step(step, context)
        else:
            # General step - use AI to determine and perform action
            return await self._perform_general_step(step, context)
    
    async def _perform_analysis_step(self, step: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform analysis-related steps"""
        prompt = f"""
        Perform the following analysis step:
        
        Step: {step.get('description', '')}
        Context: {context}
        
        Provide a detailed analysis with:
        1. Key findings
        2. Important insights
        3. Recommendations or next steps
        4. Any relevant data or metrics
        
        Format your response as a structured analysis.
        """
        
        response = await self.ai_client.chat_completion(prompt)
        
        return {
            'type': 'analysis',
            'result': response,
            'insights': self._extract_insights(response),
            'recommendations': self._extract_recommendations(response)
        }
    
    async def _perform_creation_step(self, step: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform creation-related steps"""
        prompt = f"""
        Create the following:
        
        Step: {step.get('description', '')}
        Context: {context}
        
        Provide:
        1. What was created
        2. Key features or components
        3. Quality metrics
        4. File locations or references
        
        Format your response as a creation summary.
        """
        
        response = await self.ai_client.chat_completion(prompt)
        
        return {
            'type': 'creation',
            'result': response,
            'created_items': self._extract_created_items(response),
            'quality_score': self._assess_quality(response)
        }
    
    async def _perform_search_step(self, step: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform search-related steps"""
        prompt = f"""
        Search for the following:
        
        Step: {step.get('description', '')}
        Context: {context}
        
        Provide:
        1. Search results summary
        2. Key findings
        3. Sources or references
        4. Relevance assessment
        
        Format your response as a search report.
        """
        
        response = await self.ai_client.chat_completion(prompt)
        
        return {
            'type': 'search',
            'result': response,
            'sources': self._extract_sources(response),
            'relevance_score': self._assess_relevance(response)
        }
    
    async def _perform_execution_step(self, step: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform execution-related steps"""
        prompt = f"""
        Execute the following action:
        
        Step: {step.get('description', '')}
        Context: {context}
        
        Provide:
        1. What was executed
        2. Results achieved
        3. Performance metrics
        4. Any outputs or artifacts
        
        Format your response as an execution report.
        """
        
        response = await self.ai_client.chat_completion(prompt)
        
        return {
            'type': 'execution',
            'result': response,
            'metrics': self._extract_metrics(response),
            'success_rate': self._assess_success_rate(response)
        }
    
    async def _perform_general_step(self, step: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform general steps using AI interpretation"""
        prompt = f"""
        Handle the following step:
        
        Step: {step.get('description', '')}
        Context: {context}
        
        Analyze what needs to be done and provide:
        1. Interpretation of the step
        2. Actions taken
        3. Results achieved
        4. Any issues or recommendations
        
        Format your response as a step completion report.
        """
        
        response = await self.ai_client.chat_completion(prompt)
        
        return {
            'type': 'general',
            'result': response,
            'interpretation': self._extract_interpretation(response),
            'completion_status': self._assess_completion(response)
        }
    
    async def _compile_results(self, execution_result: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Compile final results from all executed steps"""
        successful_steps = execution_result.get('steps_executed', [])
        failed_steps = execution_result.get('steps_failed', [])
        
        # Compile outputs from successful steps
        compiled_outputs = []
        for step_result in successful_steps:
            if step_result.get('output'):
                compiled_outputs.append({
                    'step': step_result.get('title'),
                    'output': step_result['output']
                })
        
        # Generate summary
        summary_prompt = f"""
        Compile and summarize the results of the following executed task plan:
        
        Original Task: {execution_result.get('task_description', '')}
        Context: {context}
        
        Successful Steps: {len(successful_steps)}
        Failed Steps: {len(failed_steps)}
        
        Step Results:
        {compiled_outputs}
        
        Provide a comprehensive final summary including:
        1. Overall task completion status
        2. Key achievements
        3. Deliverables created
        4. Quality assessment
        5. Recommendations for future work
        """
        
        final_summary = await self.ai_client.chat_completion(summary_prompt)
        
        return {
            'summary': final_summary,
            'outputs': compiled_outputs,
            'completion_rate': len(successful_steps) / (len(successful_steps) + len(failed_steps)) if (successful_steps or failed_steps) else 0,
            'success_count': len(successful_steps),
            'failure_count': len(failed_steps)
        }
    
    def _create_execution_summary(self, execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """Create a summary of the execution"""
        return {
            'total_steps': len(execution_result.get('steps_executed', [])) + len(execution_result.get('steps_failed', [])),
            'successful_steps': len(execution_result.get('steps_executed', [])),
            'failed_steps': len(execution_result.get('steps_failed', [])),
            'success_rate': len(execution_result.get('steps_executed', [])) / max(1, len(execution_result.get('steps_executed', [])) + len(execution_result.get('steps_failed', []))),
            'execution_time': self._calculate_execution_time(execution_result),
            'status': execution_result.get('status', 'unknown')
        }
    
    def _calculate_execution_time(self, execution_result: Dict[str, Any]) -> float:
        """Calculate total execution time"""
        try:
            start_time = execution_result.get('start_time')
            end_time = execution_result.get('end_time')
            
            if start_time and end_time:
                from datetime import datetime
                start = datetime.fromisoformat(start_time)
                end = datetime.fromisoformat(end_time)
                return (end - start).total_seconds()
        except Exception:
            pass
        
        return 0.0
    
    # Helper methods for extracting information from AI responses
    def _extract_insights(self, response: str) -> List[str]:
        # Simple extraction - can be improved with more sophisticated parsing
        return [line.strip() for line in response.split('\n') if line.strip().startswith('-')]
    
    def _extract_recommendations(self, response: str) -> List[str]:
        # Extract recommendations based on common patterns
        recommendations = []
        for line in response.split('\n'):
            if any(keyword in line.lower() for keyword in ['recommend', 'suggest', 'should', '建议', '推荐']):
                recommendations.append(line.strip())
        return recommendations
    
    def _extract_created_items(self, response: str) -> List[str]:
        # Extract created items
        items = []
        for line in response.split('\n'):
            if any(keyword in line.lower() for keyword in ['created', 'generated', 'built', '生成', '创建']):
                items.append(line.strip())
        return items
    
    def _extract_sources(self, response: str) -> List[str]:
        # Extract source references
        import re
        urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', response)
        return urls
    
    def _extract_metrics(self, response: str) -> Dict[str, Any]:
        # Extract numeric metrics
        metrics = {}
        import re
        numbers = re.findall(r'(\w+):\s*(\d+(?:\.\d+)?)', response)
        for key, value in numbers:
            try:
                metrics[key] = float(value)
            except ValueError:
                metrics[key] = value
        return metrics
    
    def _extract_interpretation(self, response: str) -> str:
        # Extract interpretation summary
        lines = response.split('\n')
        return '\n'.join(lines[:3]) if lines else response[:200]
    
    def _assess_quality(self, response: str) -> float:
        # Simple quality assessment based on response length and structure
        score = min(1.0, len(response) / 500)  # Longer responses get higher scores up to 500 chars
        if response.count('\n') > 5:  # Structured responses get bonus
            score += 0.2
        return min(1.0, score)
    
    def _assess_relevance(self, response: str) -> float:
        # Simple relevance assessment
        score = 0.5  # Base score
        if len(response) > 100:  # Detailed responses
            score += 0.3
        if any(keyword in response.lower() for keyword in ['relevant', 'important', 'key', '重要', '关键']):
            score += 0.2
        return min(1.0, score)
    
    def _assess_success_rate(self, response: str) -> float:
        # Assess success rate from response
        if any(keyword in response.lower() for keyword in ['success', 'completed', 'finished', '成功', '完成']):
            return 1.0
        elif any(keyword in response.lower() for keyword in ['partial', 'some', '部分']):
            return 0.5
        else:
            return 0.0
    
    def _assess_completion(self, response: str) -> str:
        # Assess completion status
        if any(keyword in response.lower() for keyword in ['complete', 'finished', 'done', '完成', '结束']):
            return 'completed'
        elif any(keyword in response.lower() for keyword in ['in progress', 'ongoing', '进行中']):
            return 'in_progress'
        else:
            return 'unknown'
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    async def shutdown(self):
        """Shutdown the task executor"""
        await self.ai_client.shutdown()
        await super().shutdown()