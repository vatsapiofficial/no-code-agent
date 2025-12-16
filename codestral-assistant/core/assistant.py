"""
Main Codestral Assistant class for handling AI interactions.
"""

import asyncio
import json
import aiohttp
from typing import Optional, Dict, Any, List
import logging
from pathlib import Path

from .config import Config


class CodestralAssistant:
    """Main assistant class for Codestral API interactions."""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = self._setup_logger()
        self.session: Optional[aiohttp.ClientSession] = None
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logging configuration."""
        logger = logging.getLogger("codestral-assistant")
        logger.setLevel(logging.DEBUG if self.config.verbose else logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self._ensure_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self._close_session()
    
    async def _ensure_session(self):
        """Ensure HTTP session is available."""
        if self.session is None:
            timeout = aiohttp.ClientTimeout(total=self.config.get("api.timeout", 30))
            self.session = aiohttp.ClientSession(timeout=timeout)
    
    async def _close_session(self):
        """Close HTTP session."""
        if self.session:
            await self.session.close()
            self.session = None
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.1,
        max_tokens: Optional[int] = None
    ) -> str:
        """Send chat request to Codestral API."""
        await self._ensure_session()
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": temperature
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with self.session.post(
                f"{self.config.base_url}/chat/completions",
                headers=headers,
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    error_text = await response.text()
                    self.logger.error(f"API Error {response.status}: {error_text}")
                    raise Exception(f"API request failed with status {response.status}")
                    
        except aiohttp.ClientError as e:
            self.logger.error(f"Network error: {e}")
            raise Exception(f"Network error: {e}")
    
    async def analyze_code(
        self,
        code: str,
        question: Optional[str] = None,
        file_path: Optional[str] = None
    ) -> str:
        """Analyze code with optional question."""
        system_prompt = self._get_code_analysis_prompt(file_path)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Code to analyze:\n\n```{self._get_language_from_path(file_path) or ''}\n{code}\n```"}
        ]
        
        if question:
            messages.append({
                "role": "user", 
                "content": f"Question: {question}"
            })
        
        return await self.chat(messages, temperature=0.1)
    
    async def suggest_improvements(
        self,
        code: str,
        file_path: Optional[str] = None,
        improvement_type: str = "general"
    ) -> str:
        """Suggest code improvements."""
        system_prompt = self._get_improvement_prompt(improvement_type, file_path)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Code to improve:\n\n```{self._get_language_from_path(file_path) or ''}\n{code}\n```"}
        ]
        
        return await self.chat(messages, temperature=0.3)
    
    async def generate_documentation(
        self,
        code: str,
        file_path: Optional[str] = None,
        format_type: str = "markdown"
    ) -> str:
        """Generate documentation for code."""
        system_prompt = self._get_documentation_prompt(format_type, file_path)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Code to document:\n\n```{self._get_language_from_path(file_path) or ''}\n{code}\n```"}
        ]
        
        return await self.chat(messages, temperature=0.2)
    
    async def refactor_code(
        self,
        code: str,
        file_path: Optional[str] = None,
        refactoring_type: str = "general",
        additional_context: str = ""
    ) -> str:
        """Refactor code based on specifications."""
        system_prompt = self._get_refactoring_prompt(refactoring_type, file_path)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Code to refactor:\n\n```{self._get_language_from_path(file_path) or ''}\n{code}\n```\n\nAdditional context: {additional_context}"}
        ]
        
        return await self.chat(messages, temperature=0.2)
    
    async def explain_code(
        self,
        code: str,
        file_path: Optional[str] = None,
        detail_level: str = "medium"
    ) -> str:
        """Explain what code does."""
        system_prompt = self._get_explanation_prompt(detail_level, file_path)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Code to explain:\n\n```{self._get_language_from_path(file_path) or ''}\n{code}\n```"}
        ]
        
        return await self.chat(messages, temperature=0.1)
    
    async def find_issues(
        self,
        code: str,
        file_path: Optional[str] = None,
        issue_types: List[str] = None
    ) -> str:
        """Find potential issues in code."""
        system_prompt = self._get_issue_detection_prompt(issue_types, file_path)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Code to analyze for issues:\n\n```{self._get_language_from_path(file_path) or ''}\n{code}\n```"}
        ]
        
        return await self.chat(messages, temperature=0.1)
    
    def _get_code_analysis_prompt(self, file_path: Optional[str]) -> str:
        """Get system prompt for code analysis."""
        language = self._get_language_from_path(file_path)
        return f"""You are a senior software engineer and code reviewer. Analyze the provided {language or 'code'} carefully and provide insights about:

1. **Functionality**: What does this code do?
2. **Structure**: How is the code organized?
3. **Quality**: Code style, readability, and best practices
4. **Performance**: Potential performance considerations
5. **Security**: Any security concerns
6. **Maintainability**: How easy is it to maintain and extend?

Provide specific, actionable feedback with examples where relevant. Be constructive and professional in your analysis."""
    
    def _get_improvement_prompt(self, improvement_type: str, file_path: Optional[str]) -> str:
        """Get system prompt for code improvements."""
        language = self._get_language_from_path(file_path)
        return f"""You are an expert {language or 'software'} developer focused on code improvement. Based on the improvement type "{improvement_type}", suggest specific enhancements to the provided code including:

1. **Code Quality**: Better naming, structure, and organization
2. **Performance**: Optimization opportunities
3. **Readability**: Clearer code and better documentation
4. **Best Practices**: Industry standards and conventions
5. **Modern Standards**: Latest language features and patterns

Provide before/after examples and explain why each improvement is beneficial."""
    
    def _get_documentation_prompt(self, format_type: str, file_path: Optional[str]) -> str:
        """Get system prompt for documentation generation."""
        language = self._get_language_from_path(file_path)
        return f"""You are a technical writer and software documentation expert. Generate comprehensive documentation for the provided {language or 'code'} in {format_type} format including:

1. **Overview**: Purpose and functionality
2. **Usage Examples**: How to use the code
3. **Parameters**: Input/output specifications
4. **API Reference**: Functions, classes, and methods
5. **Best Practices**: Recommended usage patterns
6. **Troubleshooting**: Common issues and solutions

Format the documentation clearly with proper headings, code examples, and cross-references."""
    
    def _get_refactoring_prompt(self, refactoring_type: str, file_path: Optional[str]) -> str:
        """Get system prompt for code refactoring."""
        language = self._get_language_from_path(file_path)
        return f"""You are an expert software refactoring specialist. Focus on "{refactoring_type}" refactoring for the provided {language or 'code'}. Provide:

1. **Refactored Code**: Complete, working implementation
2. **Explanation**: Why these changes improve the code
3. **Benefits**: Specific improvements achieved
4. **Migration Notes**: How to transition from old to new code

Ensure the refactored code maintains the same functionality while improving quality, performance, or maintainability."""
    
    def _get_explanation_prompt(self, detail_level: str, file_path: Optional[str]) -> str:
        """Get system prompt for code explanation."""
        language = self._get_language_from_path(file_path)
        return f"""You are a patient and knowledgeable programming instructor. Explain the provided {language or 'code'} at a {detail_level} level of detail including:

1. **Purpose**: What problem does this solve?
2. **Logic Flow**: Step-by-step execution
3. **Key Concepts**: Important programming concepts used
4. **Real-world Analogy**: Relate to familiar concepts if helpful
5. **Learning Points**: What concepts can be learned from this code

Adapt your explanation style to be educational and easy to understand."""
    
    def _get_issue_detection_prompt(self, issue_types: Optional[List[str]], file_path: Optional[str]) -> str:
        """Get system prompt for issue detection."""
        language = self._get_language_from_path(file_path)
        issue_list = ", ".join(issue_types) if issue_types else "bugs, security issues, performance problems, and code quality issues"
        return f"""You are a code quality expert. Analyze the provided {language or 'code'} for {issue_list}. For each issue found, provide:

1. **Issue Type**: Category of the problem
2. **Location**: Where in the code it occurs
3. **Severity**: How critical is this issue
4. **Explanation**: Why this is a problem
5. **Solution**: How to fix or improve it
6. **Prevention**: How to avoid similar issues in the future

Be thorough and provide actionable recommendations."""
    
    def _get_language_from_path(self, file_path: Optional[str]) -> Optional[str]:
        """Determine programming language from file extension."""
        if not file_path:
            return None
        
        extension = Path(file_path).suffix.lower()
        language_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.h': 'c',
            '.cs': 'csharp',
            '.go': 'go',
            '.rs': 'rust',
            '.php': 'php',
            '.rb': 'ruby',
            '.swift': 'swift',
            '.kt': 'kotlin',
            '.scala': 'scala'
        }
        
        return language_map.get(extension)
    
    async def health_check(self) -> Dict[str, Any]:
        """Check API connectivity and configuration."""
        try:
            response = await self.chat([
                {"role": "user", "content": "Hello, this is a connectivity test."}
            ], max_tokens=10)
            
            return {
                "status": "healthy",
                "api_key_configured": bool(self.config.api_key),
                "model": self.config.model,
                "base_url": self.config.base_url,
                "response_preview": response[:50] + "..." if len(response) > 50 else response
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "api_key_configured": bool(self.config.api_key),
                "model": self.config.model,
                "base_url": self.config.base_url
            }