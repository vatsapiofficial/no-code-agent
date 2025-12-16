"""
Advanced example: Creating custom agents and extending the system
"""

import asyncio
import json
from pathlib import Path
from typing import Dict, Any, List

# Add the project root to Python path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from src.core.base_agent import BaseAgent
from src.utils.ai_client import AIClient
from src.utils.logger import get_agent_logger


class CodeReviewAgent(BaseAgent):
    """Custom agent for code review and analysis"""
    
    def __init__(self, config: Dict[str, Any], settings):
        super().__init__(config, settings)
        self.ai_client = AIClient(settings)
        self.review_criteria = config.get('review_criteria', [
            'code_quality',
            'security',
            'performance',
            'best_practices'
        ])
    
    async def initialize(self):
        """Initialize the code review agent"""
        await self.ai_client.initialize()
        self.log_action("initialized", f"Review criteria: {', '.join(self.review_criteria)}")
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Review code based on input"""
        code = input_data.get('code', '')
        language = input_data.get('language', 'python')
        
        if not code:
            return {
                'status': 'error',
                'message': 'No code provided for review'
            }
        
        self.log_action("review_started", f"Reviewing {len(code)} characters of {language} code")
        
        # Perform comprehensive code review
        review_result = await self._perform_code_review(code, language)
        
        self.log_action("review_completed", f"Found {len(review_result.get('issues', []))} issues")
        
        return {
            'status': 'success',
            'review_result': review_result,
            'summary': self._generate_review_summary(review_result)
        }
    
    async def _perform_code_review(self, code: str, language: str) -> Dict[str, Any]:
        """Perform detailed code review"""
        
        prompt = f"""
        Perform a comprehensive code review for the following {language} code:
        
        ```{language}
        {code}
        ```
        
        Review the code against these criteria:
        {', '.join(self.review_criteria)}
        
        Provide a detailed analysis including:
        1. Overall assessment
        2. Specific issues found (with line numbers if possible)
        3. Security concerns
        4. Performance optimizations
        5. Best practices compliance
        6. Suggested improvements
        7. Code rating (1-10)
        
        Format your response as a structured review.
        """
        
        response = await self.ai_client.chat_completion(prompt, max_tokens=1500)
        
        # Parse the review response
        return self._parse_review_response(response)
    
    def _parse_review_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response into structured review data"""
        
        # Extract rating
        rating_match = None
        import re
        rating_pattern = r'rating[:\s]*(\d+(?:\.\d+)?)'
        rating_match = re.search(rating_pattern, response.lower())
        rating = float(rating_match.group(1)) if rating_match else 5.0
        
        # Extract issues (look for common issue patterns)
        issues = []
        lines = response.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['issue', 'problem', 'error', 'warning', 'concern']):
                if len(line.strip()) > 10:  # Avoid very short lines
                    issues.append(line.strip())
        
        # Extract suggestions
        suggestions = []
        for line in lines:
            if any(keyword in line.lower() for keyword in ['suggest', 'recommend', 'should', 'could']):
                if len(line.strip()) > 10:
                    suggestions.append(line.strip())
        
        return {
            'overall_assessment': response[:500] + "..." if len(response) > 500 else response,
            'rating': rating,
            'issues': issues[:10],  # Limit to 10 issues
            'suggestions': suggestions[:10],  # Limit to 10 suggestions
            'full_review': response
        }
    
    def _generate_review_summary(self, review_result: Dict[str, Any]) -> str:
        """Generate a summary of the review"""
        rating = review_result.get('rating', 0)
        issues_count = len(review_result.get('issues', []))
        suggestions_count = len(review_result.get('suggestions', []))
        
        if rating >= 8:
            quality = "Excellent"
        elif rating >= 6:
            quality = "Good"
        elif rating >= 4:
            quality = "Fair"
        else:
            quality = "Needs Improvement"
        
        return f"Code quality: {quality} (Rating: {rating}/10). Found {issues_count} issues and {suggestions_count} suggestions."
    
    async def shutdown(self):
        """Shutdown the code review agent"""
        await self.ai_client.shutdown()
        await super().shutdown()


class DataAnalysisAgent(BaseAgent):
    """Custom agent for data analysis tasks"""
    
    def __init__(self, config: Dict[str, Any], settings):
        super().__init__(config, settings)
        self.ai_client = AIClient(settings)
        self.analysis_types = config.get('analysis_types', [
            'statistical',
            'trends',
            'anomalies',
            'correlations'
        ])
    
    async def initialize(self):
        """Initialize the data analysis agent"""
        await self.ai_client.initialize()
        self.log_action("initialized", f"Analysis types: {', '.join(self.analysis_types)}")
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze data based on input"""
        data = input_data.get('data', '')
        analysis_type = input_data.get('analysis_type', 'general')
        
        if not data:
            return {
                'status': 'error',
                'message': 'No data provided for analysis'
            }
        
        self.log_action("analysis_started", f"Analyzing data with {analysis_type} analysis")
        
        # Perform data analysis
        analysis_result = await self._perform_data_analysis(data, analysis_type)
        
        self.log_action("analysis_completed", f"Analysis type: {analysis_type}")
        
        return {
            'status': 'success',
            'analysis_result': analysis_result,
            'insights': self._extract_insights(analysis_result)
        }
    
    async def _perform_data_analysis(self, data: str, analysis_type: str) -> Dict[str, Any]:
        """Perform detailed data analysis"""
        
        prompt = f"""
        Perform a {analysis_type} analysis on the following data:
        
        {data}
        
        Provide a comprehensive analysis including:
        1. Data overview and characteristics
        2. Key findings and patterns
        3. Statistical insights
        4. Trends or anomalies detected
        5. Correlations or relationships
        6. Actionable recommendations
        7. Data quality assessment
        
        Format your response as a structured analysis report.
        """
        
        response = await self.ai_client.chat_completion(prompt, max_tokens=1200)
        
        return self._parse_analysis_response(response, analysis_type)
    
    def _parse_analysis_response(self, response: str, analysis_type: str) -> Dict[str, Any]:
        """Parse AI response into structured analysis data"""
        
        return {
            'analysis_type': analysis_type,
            'findings': response,
            'key_insights': self._extract_key_insights(response),
            'recommendations': self._extract_recommendations(response),
            'data_quality': self._assess_data_quality(response)
        }
    
    def _extract_insights(self, analysis_result: Dict[str, Any]) -> List[str]:
        """Extract key insights from analysis"""
        insights = []
        findings = analysis_result.get('findings', '')
        
        # Simple extraction based on common patterns
        lines = findings.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['insight', 'finding', 'pattern', 'trend']):
                if len(line.strip()) > 20:
                    insights.append(line.strip())
        
        return insights[:5]  # Limit to 5 key insights
    
    def _extract_key_insights(self, response: str) -> List[str]:
        """Extract key insights from response"""
        # Simple implementation - can be enhanced
        return [line.strip() for line in response.split('\n') if line.strip() and len(line.strip()) > 30][:3]
    
    def _extract_recommendations(self, response: str) -> List[str]:
        """Extract recommendations from response"""
        recommendations = []
        for line in response.split('\n'):
            if any(keyword in line.lower() for keyword in ['recommend', 'suggest', 'should', '建议']):
                if len(line.strip()) > 15:
                    recommendations.append(line.strip())
        return recommendations[:3]
    
    def _assess_data_quality(self, response: str) -> str:
        """Assess data quality based on analysis"""
        if 'quality' in response.lower() or 'complete' in response.lower():
            return 'Good'
        elif 'incomplete' in response.lower() or 'missing' in response.lower():
            return 'Fair'
        else:
            return 'Unknown'
    
    async def shutdown(self):
        """Shutdown the data analysis agent"""
        await self.ai_client.shutdown()
        await super().shutdown()


async def example_custom_agents():
    """Example: Using custom agents"""
    print("=== Custom Agents Example ===")
    
    # Setup
    settings = Settings("config/settings.yaml")
    
    # Create custom agents
    code_review_config = {
        'review_criteria': ['code_quality', 'security', 'performance', 'readability'],
        'max_iterations': 5
    }
    
    data_analysis_config = {
        'analysis_types': ['statistical', 'trends', 'patterns'],
        'max_iterations': 5
    }
    
    code_reviewer = CodeReviewAgent(code_review_config, settings)
    data_analyst = DataAnalysisAgent(data_analysis_config, settings)
    
    try:
        # Initialize agents
        await code_reviewer.start()
        await data_analyst.start()
        
        # Test code review agent
        print("\n1. Testing Code Review Agent")
        test_code = """
def calculate_average(numbers):
    if not numbers:
        return 0
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)
        """
        
        code_review_input = {
            'code': test_code,
            'language': 'python'
        }
        
        review_result = await code_reviewer.process(code_review_input)
        
        if review_result['status'] == 'success':
            print(f"Code Review Summary: {review_result['summary']}")
            print(f"Rating: {review_result['review_result']['rating']}/10")
            print(f"Issues found: {len(review_result['review_result']['issues'])}")
        
        # Test data analysis agent
        print("\n2. Testing Data Analysis Agent")
        test_data = """
Sales data for Q1 2024:
January: $50,000
February: $65,000
March: $78,000
Customer growth: 15% month over month
Return rate: 2.3%
        """
        
        data_analysis_input = {
            'data': test_data,
            'analysis_type': 'trends'
        }
        
        analysis_result = await data_analyst.process(data_analysis_input)
        
        if analysis_result['status'] == 'success':
            print("Data Analysis completed!")
            print(f"Key insights: {len(analysis_result['insights'])} insights found")
            for insight in analysis_result['insights']:
                print(f"  - {insight}")
        
    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        # Shutdown agents
        await code_reviewer.shutdown()
        await data_analyst.shutdown()


async def example_extended_coordinator():
    """Example: Extended coordinator with custom agents"""
    print("\n=== Extended Coordinator Example ===")
    
    from src.core.agent_coordinator import AgentCoordinator
    
    settings = Settings("config/settings.yaml")
    
    # Create coordinator
    coordinator = AgentCoordinator(settings)
    
    try:
        await coordinator.start()
        
        # Add custom agents to coordinator
        code_review_config = {'review_criteria': ['quality', 'security']}
        coordinator.agents['code_reviewer'] = CodeReviewAgent(code_review_config, settings)
        await coordinator.agents['code_reviewer'].start()
        
        # Create a complex task that uses multiple agents
        task_description = """
        Perform a complete code quality assessment for a Python web application:
        1. Review the code structure and quality
        2. Analyze performance patterns
        3. Identify security vulnerabilities
        4. Suggest improvements and optimizations
        """
        
        # For this example, we'll use the task planner and executor
        # In a real implementation, you might route specific subtasks to custom agents
        result = await coordinator.process_task(task_description, {"type": "code_review"})
        
        print(f"Extended task completed!")
        print(f"Success rate: {result['execution_summary']['success_rate']:.1%}")
        
    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        await coordinator.shutdown()


async def main():
    """Run custom agent examples"""
    print("No-Code Agent System - Custom Agents Example")
    print("=" * 60)
    
    # Check configuration
    config_path = Path("config/settings.yaml")
    if not config_path.exists():
        print("Warning: config/settings.yaml not found.")
        print("Please set up your configuration before running examples.")
        return
    
    # Run examples
    await example_custom_agents()
    await example_extended_coordinator()
    
    print("\nCustom agents examples completed!")


if __name__ == "__main__":
    asyncio.run(main())