"""
Validation utilities for the No-Code Agent System
"""

import re
import json
from typing import Dict, Any, List, Optional, Union, Callable
from datetime import datetime


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


class Validator:
    """Validation utility for various data types and formats"""
    
    @staticmethod
    def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> List[str]:
        """Validate that all required fields are present and not None"""
        errors = []
        
        for field in required_fields:
            if field not in data:
                errors.append(f"Required field '{field}' is missing")
            elif data[field] is None:
                errors.append(f"Required field '{field}' cannot be None")
            elif isinstance(data[field], str) and not data[field].strip():
                errors.append(f"Required field '{field}' cannot be empty")
        
        return errors
    
    @staticmethod
    def validate_string(value: Any, field_name: str, min_length: int = 0, max_length: int = None) -> List[str]:
        """Validate string field"""
        errors = []
        
        if not isinstance(value, str):
            errors.append(f"Field '{field_name}' must be a string")
            return errors
        
        if len(value) < min_length:
            errors.append(f"Field '{field_name}' must be at least {min_length} characters long")
        
        if max_length and len(value) > max_length:
            errors.append(f"Field '{field_name}' must be at most {max_length} characters long")
        
        return errors
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL format"""
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return bool(re.match(pattern, url))
    
    @staticmethod
    def validate_json(json_string: str) -> tuple[bool, Optional[Dict[str, Any]]]:
        """Validate JSON string and parse it"""
        try:
            parsed = json.loads(json_string)
            return True, parsed
        except json.JSONDecodeError as e:
            return False, None
    
    @staticmethod
    def validate_number(value: Any, field_name: str, min_value: float = None, max_value: float = None) -> List[str]:
        """Validate numeric field"""
        errors = []
        
        try:
            num_value = float(value)
        except (ValueError, TypeError):
            errors.append(f"Field '{field_name}' must be a valid number")
            return errors
        
        if min_value is not None and num_value < min_value:
            errors.append(f"Field '{field_name}' must be at least {min_value}")
        
        if max_value is not None and num_value > max_value:
            errors.append(f"Field '{field_name}' must be at most {max_value}")
        
        return errors
    
    @staticmethod
    def validate_list(value: Any, field_name: str, min_items: int = 0, max_items: int = None) -> List[str]:
        """Validate list field"""
        errors = []
        
        if not isinstance(value, list):
            errors.append(f"Field '{field_name}' must be a list")
            return errors
        
        if len(value) < min_items:
            errors.append(f"Field '{field_name}' must contain at least {min_items} items")
        
        if max_items and len(value) > max_items:
            errors.append(f"Field '{field_name}' must contain at most {max_items} items")
        
        return errors
    
    @staticmethod
    def validate_datetime(value: str, field_name: str, date_format: str = "%Y-%m-%d") -> List[str]:
        """Validate datetime string"""
        errors = []
        
        try:
            datetime.strptime(value, date_format)
        except ValueError:
            errors.append(f"Field '{field_name}' must be in format {date_format}")
        
        return errors
    
    @staticmethod
    def validate_choice(value: Any, field_name: str, choices: List[Any]) -> List[str]:
        """Validate that value is in allowed choices"""
        errors = []
        
        if value not in choices:
            errors.append(f"Field '{field_name}' must be one of: {', '.join(map(str, choices))}")
        
        return errors
    
    @staticmethod
    def validate_regex(value: str, field_name: str, pattern: str) -> List[str]:
        """Validate string against regex pattern"""
        errors = []
        
        if not isinstance(value, str):
            errors.append(f"Field '{field_name}' must be a string")
            return errors
        
        if not re.match(pattern, value):
            errors.append(f"Field '{field_name}' does not match required pattern")
        
        return errors


class TaskValidator:
    """Validator specifically for task-related data"""
    
    @staticmethod
    def validate_task(task_data: Dict[str, Any]) -> List[str]:
        """Validate task data structure"""
        errors = []
        
        # Required fields
        required_fields = ['title', 'description']
        errors.extend(Validator.validate_required_fields(task_data, required_fields))
        
        # Title validation
        if 'title' in task_data:
            errors.extend(Validator.validate_string(
                task_data['title'], 
                'title', 
                min_length=1, 
                max_length=200
            ))
        
        # Description validation
        if 'description' in task_data:
            errors.extend(Validator.validate_string(
                task_data['description'], 
                'description', 
                min_length=1
            ))
        
        # Priority validation
        if 'priority' in task_data:
            errors.extend(Validator.validate_choice(
                task_data['priority'],
                'priority',
                ['low', 'medium', 'high', 'urgent']
            ))
        
        # Status validation
        if 'status' in task_data:
            errors.extend(Validator.validate_choice(
                task_data['status'],
                'status',
                ['pending', 'planning', 'executing', 'completed', 'failed', 'cancelled']
            ))
        
        return errors
    
    @staticmethod
    def validate_plan(plan_data: Dict[str, Any]) -> List[str]:
        """Validate plan data structure"""
        errors = []
        
        # Required fields
        required_fields = ['task_description', 'steps']
        errors.extend(Validator.validate_required_fields(plan_data, required_fields))
        
        # Steps validation
        if 'steps' in plan_data:
            if not isinstance(plan_data['steps'], list):
                errors.append("Plan steps must be a list")
            else:
                for i, step in enumerate(plan_data['steps']):
                    if not isinstance(step, dict):
                        errors.append(f"Step {i+1} must be a dictionary")
                        continue
                    
                    # Validate step structure
                    step_errors = TaskValidator._validate_step(step, i+1)
                    errors.extend(step_errors)
        
        return errors
    
    @staticmethod
    def _validate_step(step: Dict[str, Any], step_number: int) -> List[str]:
        """Validate individual step structure"""
        errors = []
        
        # Required step fields
        required_fields = ['step_number', 'title', 'description']
        for field in required_fields:
            if field not in step:
                errors.append(f"Step {step_number} missing required field: {field}")
        
        # Step number validation
        if 'step_number' in step and step['step_number'] != step_number:
            errors.append(f"Step {step_number} has incorrect step_number: {step['step_number']}")
        
        # Title validation
        if 'title' in step:
            errors.extend(Validator.validate_string(
                step['title'],
                f'step_{step_number}_title',
                min_length=1,
                max_length=100
            ))
        
        # Complexity validation
        if 'complexity' in step:
            errors.extend(Validator.validate_choice(
                step['complexity'],
                f'step_{step_number}_complexity',
                ['low', 'medium', 'high']
            ))
        
        # Dependencies validation
        if 'dependencies' in step:
            if not isinstance(step['dependencies'], list):
                errors.append(f"Step {step_number} dependencies must be a list")
        
        return errors


class ConfigValidator:
    """Validator for configuration data"""
    
    @staticmethod
    def validate_config(config_data: Dict[str, Any]) -> List[str]:
        """Validate configuration structure"""
        errors = []
        
        # Check for api_keys section
        if 'api_keys' in config_data:
            api_keys = config_data['api_keys']
            if not isinstance(api_keys, dict):
                errors.append("api_keys must be a dictionary")
            else:
                for service, key in api_keys.items():
                    if not isinstance(key, str):
                        errors.append(f"API key for {service} must be a string")
        
        # Check for agents section
        if 'agents' in config_data:
            agents = config_data['agents']
            if not isinstance(agents, dict):
                errors.append("agents must be a dictionary")
            else:
                for agent_name, agent_config in agents.items():
                    if not isinstance(agent_config, dict):
                        errors.append(f"Agent {agent_name} config must be a dictionary")
        
        # Check for logging section
        if 'logging' in config_data:
            logging_config = config_data['logging']
            if 'level' in logging_config:
                valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
                if logging_config['level'] not in valid_levels:
                    errors.append(f"Invalid logging level: {logging_config['level']}")
        
        return errors


def validate_and_raise(validator_func: Callable, data: Any, *args, **kwargs) -> bool:
    """
    Validate data using provided validator function and raise ValidationError if invalid
    
    Args:
        validator_func: Function that returns list of validation errors
        data: Data to validate
        *args, **kwargs: Additional arguments for validator function
    
    Returns:
        True if validation passes
    
    Raises:
        ValidationError: If validation fails
    """
    errors = validator_func(data, *args, **kwargs)
    
    if errors:
        error_message = "Validation failed:\n" + "\n".join(f"- {error}" for error in errors)
        raise ValidationError(error_message)
    
    return True