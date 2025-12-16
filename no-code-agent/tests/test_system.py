"""
Test suite for the No-Code Agent System
"""

import pytest
import asyncio
import tempfile
import json
from pathlib import Path
from unittest.mock import Mock, AsyncMock, patch

# Add the project root to Python path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from src.core.agent_coordinator import AgentCoordinator
from src.core.task_manager import TaskManager
from src.core.base_agent import BaseAgent
from src.agents.task_planner import TaskPlanner
from src.agents.task_executor import TaskExecutor
from src.utils.ai_client import AIClient
from src.utils.validation import TaskValidator, ConfigValidator
from config.settings import Settings


class TestSettings:
    """Test configuration settings"""
    
    @pytest.fixture
    def temp_config_dir(self):
        """Create temporary config directory"""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield Path(temp_dir)
    
    @pytest.fixture
    def test_settings(self, temp_config_dir):
        """Create test settings instance"""
        config_file = temp_config_dir / "test_settings.yaml"
        
        # Create test configuration
        test_config = {
            'api_keys': {
                'codestral': 'test_api_key'
            },
            'agents': {
                'planner': {
                    'type': 'task_planner',
                    'model': 'codestral',
                    'max_iterations': 5
                },
                'executor': {
                    'type': 'task_executor',
                    'model': 'codestral',
                    'timeout': 60
                }
            },
            'logging': {
                'level': 'DEBUG'
            }
        }
        
        # Save test config
        import yaml
        with open(config_file, 'w') as f:
            yaml.dump(test_config, f)
        
        return Settings(str(config_file))


class TestTaskValidator:
    """Test task validation functionality"""
    
    def test_validate_valid_task(self):
        """Test validation of a valid task"""
        valid_task = {
            'title': 'Test Task',
            'description': 'This is a test task',
            'priority': 'medium',
            'status': 'pending'
        }
        
        errors = TaskValidator.validate_task(valid_task)
        assert len(errors) == 0
    
    def test_validate_missing_required_fields(self):
        """Test validation with missing required fields"""
        invalid_task = {
            'title': 'Test Task'
            # Missing 'description'
        }
        
        errors = TaskValidator.validate_task(invalid_task)
        assert len(errors) > 0
        assert any('description' in error for error in errors)
    
    def test_validate_invalid_priority(self):
        """Test validation with invalid priority"""
        invalid_task = {
            'title': 'Test Task',
            'description': 'This is a test task',
            'priority': 'invalid_priority'
        }
        
        errors = TaskValidator.validate_task(invalid_task)
        assert len(errors) > 0
        assert any('priority' in error for error in errors)
    
    def test_validate_empty_title(self):
        """Test validation with empty title"""
        invalid_task = {
            'title': '',  # Empty title
            'description': 'This is a test task'
        }
        
        errors = TaskValidator.validate_task(invalid_task)
        assert len(errors) > 0


class TestConfigValidator:
    """Test configuration validation"""
    
    def test_validate_valid_config(self):
        """Test validation of a valid configuration"""
        valid_config = {
            'api_keys': {
                'codestral': 'test_key',
                'github': 'test_github_key'
            },
            'agents': {
                'planner': {
                    'type': 'task_planner',
                    'model': 'codestral'
                }
            },
            'logging': {
                'level': 'INFO'
            }
        }
        
        errors = ConfigValidator.validate_config(valid_config)
        assert len(errors) == 0
    
    def test_validate_invalid_api_keys(self):
        """Test validation with invalid API keys structure"""
        invalid_config = {
            'api_keys': 'not_a_dict'  # Should be a dict
        }
        
        errors = ConfigValidator.validate_config(invalid_config)
        assert len(errors) > 0
        assert any('api_keys' in error for error in errors)
    
    def test_validate_invalid_logging_level(self):
        """Test validation with invalid logging level"""
        invalid_config = {
            'logging': {
                'level': 'INVALID_LEVEL'
            }
        }
        
        errors = ConfigValidator.validate_config(invalid_config)
        assert len(errors) > 0
        assert any('logging' in error for error in errors)


class MockAgent(BaseAgent):
    """Mock agent for testing"""
    
    def __init__(self, config, settings):
        super().__init__(config, settings)
        self.processed_inputs = []
    
    async def initialize(self):
        self.is_running = True
    
    async def process(self, input_data):
        self.processed_inputs.append(input_data)
        return {
            'status': 'success',
            'result': f"Processed: {input_data}",
            'agent_id': self.agent_id
        }


class TestBaseAgent:
    """Test base agent functionality"""
    
    @pytest.fixture
    def mock_agent(self, test_settings):
        """Create a mock agent for testing"""
        config = {'test_param': 'test_value'}
        return MockAgent(config, test_settings)
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self, mock_agent):
        """Test agent initialization"""
        assert not mock_agent.is_running
        await mock_agent.initialize()
        assert mock_agent.is_running
    
    @pytest.mark.asyncio
    async def test_agent_processing(self, mock_agent):
        """Test agent processing"""
        await mock_agent.initialize()
        
        input_data = {'test': 'data'}
        result = await mock_agent.process(input_data)
        
        assert result['status'] == 'success'
        assert input_data in mock_agent.processed_inputs
    
    @pytest.mark.asyncio
    async def test_agent_shutdown(self, mock_agent):
        """Test agent shutdown"""
        await mock_agent.start()
        assert mock_agent.is_running
        
        await mock_agent.shutdown()
        assert not mock_agent.is_running


class TestTaskManager:
    """Test task management functionality"""
    
    @pytest.fixture
    def task_manager(self, test_settings):
        """Create task manager for testing"""
        return TaskManager(test_settings)
    
    @pytest.mark.asyncio
    async def test_create_task(self, task_manager):
        """Test task creation"""
        task_data = {
            'title': 'Test Task',
            'description': 'Test description',
            'priority': 'high'
        }
        
        task_id = await task_manager.create_task(task_data)
        assert task_id is not None
        
        task = await task_manager.get_task(task_id)
        assert task is not None
        assert task['title'] == 'Test Task'
        assert task['priority'] == 'high'
    
    @pytest.mark.asyncio
    async def test_update_task(self, task_manager):
        """Test task updating"""
        # Create task
        task_data = {
            'title': 'Original Title',
            'description': 'Original description'
        }
        task_id = await task_manager.create_task(task_data)
        
        # Update task
        updates = {
            'title': 'Updated Title',
            'status': 'in_progress'
        }
        success = await task_manager.update_task(task_id, updates)
        assert success
        
        # Verify update
        task = await task_manager.get_task(task_id)
        assert task['title'] == 'Updated Title'
        assert task['status'] == 'in_progress'
    
    @pytest.mark.asyncio
    async def test_delete_task(self, task_manager):
        """Test task deletion"""
        task_data = {
            'title': 'Task to Delete',
            'description': 'Will be deleted'
        }
        task_id = await task_manager.create_task(task_data)
        
        # Verify task exists
        task = await task_manager.get_task(task_id)
        assert task is not None
        
        # Delete task
        success = await task_manager.delete_task(task_id)
        assert success
        
        # Verify task is deleted
        task = await task_manager.get_task(task_id)
        assert task is None
    
    @pytest.mark.asyncio
    async def test_task_queue(self, task_manager):
        """Test task queue functionality"""
        # Create tasks
        task1_data = {'title': 'Task 1', 'priority': 'high'}
        task2_data = {'title': 'Task 2', 'priority': 'normal'}
        
        task1_id = await task_manager.create_task(task1_data)
        task2_id = await task_manager.create_task(task2_data)
        
        # Add to queue
        await task_manager.add_to_queue(task1_id, 'high')
        await task_manager.add_to_queue(task2_id, 'normal')
        
        # Check queue status
        status = await task_manager.get_queue_status()
        assert status['total_queued'] == 2
        assert status['priority_breakdown']['high'] == 1
        assert status['priority_breakdown']['normal'] == 1
        
        # Get next task (should be high priority)
        next_task = await task_manager.get_next_task()
        assert next_task['id'] == task1_id


class TestAIClient:
    """Test AI client functionality"""
    
    @pytest.fixture
    def ai_client(self, test_settings):
        """Create AI client for testing"""
        return AIClient(test_settings)
    
    @pytest.mark.asyncio
    async def test_initialize(self, ai_client):
        """Test AI client initialization"""
        # Mock the session creation
        with patch('aiohttp.ClientSession') as mock_session:
            await ai_client.initialize()
            assert ai_client.session is not None
    
    @pytest.mark.asyncio
    async def test_health_check_no_key(self, ai_client):
        """Test health check without API key"""
        ai_client.codestral_api_key = ""
        health = await ai_client.health_check()
        assert health['status'] == 'unhealthy'
        assert 'No API key' in health['reason']


class TestAgentCoordinator:
    """Test agent coordinator functionality"""
    
    @pytest.fixture
    def coordinator(self, test_settings):
        """Create agent coordinator for testing"""
        return AgentCoordinator(test_settings)
    
    @pytest.mark.asyncio
    async def test_coordinator_initialization(self, coordinator):
        """Test coordinator initialization"""
        await coordinator.start()
        
        # Check that core agents are initialized
        assert 'planner' in coordinator.agents
        assert 'executor' in coordinator.agents
        assert coordinator.agents['planner'].is_running
        assert coordinator.agents['executor'].is_running
    
    @pytest.mark.asyncio
    async def test_task_processing(self, coordinator):
        """Test task processing with mocked agents"""
        await coordinator.start()
        
        # Mock the agents to avoid actual AI calls
        coordinator.agents['planner'].create_plan = AsyncMock(return_value={
            'task_description': 'Test task',
            'steps': [
                {
                    'step_number': 1,
                    'title': 'Test Step',
                    'description': 'Test step description',
                    'complexity': 'low'
                }
            ]
        })
        
        coordinator.agents['executor'].execute_plan = AsyncMock(return_value={
            'status': 'completed',
            'summary': 'Task completed successfully'
        })
        
        # Process a test task
        task_description = "Test task description"
        context = {'test': 'context'}
        
        result = await coordinator.process_task(task_description, context)
        
        assert result['status'] == 'completed'
        assert 'final_result' in result
    
    @pytest.mark.asyncio
    async def test_shutdown(self, coordinator):
        """Test coordinator shutdown"""
        await coordinator.start()
        
        # Mock agent shutdown to avoid errors
        for agent in coordinator.agents.values():
            agent.shutdown = AsyncMock()
        
        await coordinator.shutdown()
        
        # Verify all agents were shut down
        for agent in coordinator.agents.values():
            agent.shutdown.assert_called_once()


# Integration tests
class TestIntegration:
    """Integration tests for the complete system"""
    
    @pytest.mark.asyncio
    async def test_end_to_end_workflow(self):
        """Test complete end-to-end workflow"""
        # This would be a full integration test
        # For now, we'll skip it as it requires actual API keys
        pass


if __name__ == "__main__":
    # Run the tests
    pytest.main([__file__, "-v"])