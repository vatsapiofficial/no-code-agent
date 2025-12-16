"""
AI Client - Handles communication with AI services like Codestral
"""

import aiohttp
import asyncio
import logging
from typing import Dict, Any, Optional
import json


class AIClient:
    """Client for interacting with AI services"""
    
    def __init__(self, settings):
        self.settings = settings
        self.logger = logging.getLogger(__name__)
        self.codestral_api_key = settings.get_api_key('codestral')
        self.codestral_base_url = "https://codestral.mistral.ai/v1"
        self.session: Optional[aiohttp.ClientSession] = None
        
        # Available endpoints
        self.endpoints = {
            'chat_completion': f"{self.codestral_base_url}/chat/completions",
            'fim_completion': f"{self.codestral_base_url}/fim/completions"
        }
    
    async def initialize(self):
        """Initialize the AI client"""
        if not self.codestral_api_key:
            self.logger.warning("No Codestral API key provided")
            return
        
        self.session = aiohttp.ClientSession()
        self.logger.info("AI Client initialized")
    
    async def chat_completion(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.7) -> str:
        """Send a chat completion request to Codestral"""
        if not self.session:
            await self.initialize()
        
        headers = {
            "Authorization": f"Bearer {self.codestral_api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "codestral-latest",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False
        }
        
        try:
            async with self.session.post(
                self.endpoints['chat_completion'],
                headers=headers,
                json=payload
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    return result['choices'][0]['message']['content']
                else:
                    error_text = await response.text()
                    self.logger.error(f"API request failed: {response.status} - {error_text}")
                    return f"Error: API request failed with status {response.status}"
                    
        except Exception as e:
            self.logger.error(f"Chat completion failed: {e}")
            return f"Error: {str(e)}"
    
    async def fim_completion(self, prompt: str, max_tokens: int = 500, temperature: float = 0.3) -> str:
        """Send a FIM (Fill-in-the-Middle) completion request to Codestral"""
        if not self.session:
            await self.initialize()
        
        headers = {
            "Authorization": f"Bearer {self.codestral_api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "codestral-latest",
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False
        }
        
        try:
            async with self.session.post(
                self.endpoints['fim_completion'],
                headers=headers,
                json=payload
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    return result.get('choices', [{}])[0].get('text', '')
                else:
                    error_text = await response.text()
                    self.logger.error(f"FIM API request failed: {response.status} - {error_text}")
                    return f"Error: API request failed with status {response.status}"
                    
        except Exception as e:
            self.logger.error(f"FIM completion failed: {e}")
            return f"Error: {str(e)}"
    
    async def generate_code(self, task_description: str, programming_language: str = "python") -> str:
        """Generate code based on a task description"""
        prompt = f"""
        Generate {programming_language} code for the following task:
        
        Task: {task_description}
        
        Requirements:
        - Write clean, well-documented code
        - Include error handling where appropriate
        - Follow best practices for {programming_language}
        - Add comments explaining key parts
        
        Provide only the code without additional explanations.
        """
        
        return await self.chat_completion(prompt, max_tokens=1500, temperature=0.3)
    
    async def analyze_code(self, code: str, analysis_type: str = "general") -> str:
        """Analyze code and provide insights"""
        prompt = f"""
        Analyze the following {analysis_type} code:
        
        ```{code}```
        
        Provide insights on:
        1. Code quality and structure
        2. Potential improvements
        3. Security considerations
        4. Performance optimization opportunities
        5. Best practices compliance
        """
        
        return await self.chat_completion(prompt, max_tokens=800, temperature=0.3)
    
    async def explain_concept(self, concept: str, context: str = "") -> str:
        """Explain a technical concept"""
        prompt = f"""
        Explain the following concept in detail:
        
        Concept: {concept}
        Context: {context}
        
        Provide:
        1. Clear definition
        2. How it works
        3. Practical examples
        4. Common use cases
        5. Related concepts
        """
        
        return await self.chat_completion(prompt, max_tokens=600, temperature=0.5)
    
    async def debug_code(self, code: str, error_message: str = "") -> str:
        """Debug code and suggest fixes"""
        prompt = f"""
        Debug the following code:
        
        ```{code}```
        
        Error message: {error_message if error_message else "No specific error provided"}
        
        Provide:
        1. Identification of potential issues
        2. Explanation of what might be causing problems
        3. Suggested fixes with explanations
        4. Prevention strategies
        """
        
        return await self.chat_completion(prompt, max_tokens=800, temperature=0.3)
    
    async def optimize_code(self, code: str, optimization_goal: str = "performance") -> str:
        """Optimize code for specific goals"""
        prompt = f"""
        Optimize the following code for {optimization_goal}:
        
        ```{code}```
        
        Provide:
        1. Optimized version of the code
        2. Explanation of optimizations made
        3. Expected performance improvements
        4. Trade-offs if any
        """
        
        return await self.chat_completion(prompt, max_tokens=1000, temperature=0.3)
    
    async def create_documentation(self, code: str, doc_type: str = "api") -> str:
        """Create documentation for code"""
        prompt = f"""
        Create {doc_type} documentation for the following code:
        
        ```{code}```
        
        Provide:
        1. Overview/Purpose
        2. Function/class descriptions
        3. Parameter descriptions
        4. Return value descriptions
        5. Usage examples
        6. Installation/Setup instructions (if applicable)
        """
        
        return await self.chat_completion(prompt, max_tokens=800, temperature=0.3)
    
    async def test_code(self, code: str, test_type: str = "unit") -> str:
        """Generate test cases for code"""
        prompt = f"""
        Generate {test_type} tests for the following code:
        
        ```{code}```
        
        Provide:
        1. Test cases covering main functionality
        2. Edge case tests
        3. Error condition tests
        4. Test setup and teardown (if needed)
        5. Expected test results
        """
        
        return await self.chat_completion(prompt, max_tokens=800, temperature=0.3)
    
    async def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current AI model"""
        return {
            "model": "codestral-latest",
            "provider": "Mistral AI",
            "base_url": self.codestral_base_url,
            "api_key_configured": bool(self.codestral_api_key),
            "endpoints": list(self.endpoints.keys())
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """Check if the AI service is healthy"""
        if not self.codestral_api_key:
            return {
                "status": "unhealthy",
                "reason": "No API key configured"
            }
        
        try:
            # Simple test request
            response = await self.chat_completion("Hello, this is a health check.", max_tokens=10)
            
            if response and not response.startswith("Error:"):
                return {
                    "status": "healthy",
                    "response_time": "fast",  # Could measure actual time
                    "model_available": True
                }
            else:
                return {
                    "status": "unhealthy",
                    "reason": "API request failed"
                }
                
        except Exception as e:
            return {
                "status": "unhealthy",
                "reason": str(e)
            }
    
    async def shutdown(self):
        """Shutdown the AI client"""
        if self.session:
            await self.session.close()
            self.session = None
        self.logger.info("AI Client shutdown")