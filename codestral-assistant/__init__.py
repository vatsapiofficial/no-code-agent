"""
Codestral Assistant - Command-line coding assistant powered by Mistral's models for Termux.

A conversational interface to your codebase, allowing you to use natural language 
to explore, modify, and interact with your projects through a powerful set of tools.
"""

__version__ = "1.0.0"
__author__ = "MiniMax Agent"
__description__ = "Command-line coding assistant powered by Mistral's models for Termux"

# Main exports
from .core.config import Config
from .core.assistant import CodestralAssistant

# Tools
from .tools.file_ops import FileOperationsTool
from .tools.code_analysis import CodeAnalysisTool
from .tools.git_ops import GitOperationsTool
from .tools.project_manager import ProjectManagerTool

# Utilities
from .utils.termux import TermuxOptimizer

# UI
from .ui.console import ConsoleInterface

__all__ = [
    "Config",
    "CodestralAssistant", 
    "FileOperationsTool",
    "CodeAnalysisTool",
    "GitOperationsTool",
    "ProjectManagerTool",
    "TermuxOptimizer",
    "ConsoleInterface"
]