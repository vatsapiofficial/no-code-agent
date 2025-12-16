#!/usr/bin/env python3
"""
Codestral Command-Line Coding Assistant
Powered by Mistral's models for Termux

A conversational interface to your codebase, allowing you to use natural language 
to explore, modify, and interact with your projects through a powerful set of tools.
"""

import argparse
import sys
import os
from pathlib import Path
from typing import Optional, List
import asyncio

from codestral_assistant.core.assistant import CodestralAssistant
from codestral_assistant.core.config import Config
from codestral_assistant.tools.file_ops import FileOperationsTool
from codestral_assistant.tools.code_analysis import CodeAnalysisTool
from codestral_assistant.tools.git_ops import GitOperationsTool
from codestral_assistant.tools.project_manager import ProjectManagerTool
from codestral_assistant.ui.console import ConsoleInterface
from codestral_assistant.utils.termux import TermuxOptimizer


def setup_parser() -> argparse.ArgumentParser:
    """Setup command line argument parser."""
    parser = argparse.ArgumentParser(
        description="Codestral Command-Line Coding Assistant for Termux",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start interactive mode
  codestral --interactive

  # Ask a question about code
  codestral "What does this function do?" --file main.py

  # Search in codebase
  codestral search --query "function_name" --type function

  # Analyze code quality
  codestral analyze --path ./src --report quality

  # Refactor code
  codestral refactor --file utils.py --pattern "old_pattern" --replacement "new_pattern"

  # Generate documentation
  codestral doc --path ./src --format markdown

  # Setup new project
  codestral init --type python --name "my-project"

  # Termux-specific optimization
  codestral optimize --termux

Environment Variables:
  CODESTRAL_API_KEY    Your Mistral Codestral API key
  CODESTRAL_MODEL      Model to use (default: codestral-latest)
  CODESTRAL_BASE_URL   API base URL (default: https://api.mistral.ai/v1)
  TERMUX_MODE         Enable Termux optimizations (default: auto)
        """
    )
    
    # Global options
    parser.add_argument(
        "--api-key", "-k",
        help="Mistral Codestral API key",
        env_var="CODESTRAL_API_KEY"
    )
    parser.add_argument(
        "--model", "-m",
        help="Model to use",
        default="codestral-latest",
        env_var="CODESTRAL_MODEL"
    )
    parser.add_argument(
        "--base-url",
        help="API base URL",
        default="https://api.mistral.ai/v1",
        env_var="CODESTRAL_BASE_URL"
    )
    parser.add_argument(
        "--termux", "-t",
        action="store_true",
        help="Enable Termux optimizations",
        env_var="TERMUX_MODE"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    
    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Interactive mode
    interactive_parser = subparsers.add_parser(
        "interactive",
        help="Start interactive conversational mode"
    )
    interactive_parser.add_argument(
        "--project-path",
        help="Project directory to work with",
        default="."
    )
    
    # Ask questions
    ask_parser = subparsers.add_parser(
        "ask",
        help="Ask a question about code or files"
    )
    ask_parser.add_argument(
        "question",
        help="Your question"
    )
    ask_parser.add_argument(
        "--file", "-f",
        help="Specific file to analyze"
    )
    ask_parser.add_argument(
        "--path", "-p",
        help="Directory path to analyze"
    )
    ask_parser.add_argument(
        "--context-lines",
        type=int,
        default=5,
        help="Number of context lines to include"
    )
    
    # Search functionality
    search_parser = subparsers.add_parser(
        "search",
        help="Search in codebase"
    )
    search_parser.add_argument(
        "--query", "-q",
        required=True,
        help="Search query"
    )
    search_parser.add_argument(
        "--type", "-t",
        choices=["function", "class", "variable", "import", "comment"],
        help="Search for specific code elements"
    )
    search_parser.add_argument(
        "--path", "-p",
        help="Directory to search in"
    )
    search_parser.add_argument(
        "--regex", "-r",
        action="store_true",
        help="Use regex search"
    )
    
    # Code analysis
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze code quality and structure"
    )
    analyze_parser.add_argument(
        "--path", "-p",
        required=True,
        help="Path to analyze"
    )
    analyze_parser.add_argument(
        "--report", "-r",
        choices=["summary", "detailed", "quality", "complexity", "security"],
        default="summary",
        help="Type of analysis report"
    )
    analyze_parser.add_argument(
        "--output", "-o",
        help="Output file for report"
    )
    
    # Code refactoring
    refactor_parser = subparsers.add_parser(
        "refactor",
        help="Refactor code using AI assistance"
    )
    refactor_parser.add_argument(
        "--file", "-f",
        required=True,
        help="File to refactor"
    )
    refactor_parser.add_argument(
        "--pattern", "-p",
        help="Pattern to find (or 'analyze' for AI suggestions)"
    )
    refactor_parser.add_argument(
        "--replacement", "-r",
        help="Replacement pattern"
    )
    refactor_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show changes without applying them"
    )
    refactor_parser.add_argument(
        "--backup",
        action="store_true",
        help="Create backup before refactoring"
    )
    
    # Documentation generation
    doc_parser = subparsers.add_parser(
        "doc",
        help="Generate documentation"
    )
    doc_parser.add_argument(
        "--path", "-p",
        required=True,
        help="Path to generate documentation for"
    )
    doc_parser.add_argument(
        "--format", "-f",
        choices=["markdown", "html", "rst"],
        default="markdown",
        help="Documentation format"
    )
    doc_parser.add_argument(
        "--output", "-o",
        help="Output file"
    )
    doc_parser.add_argument(
        "--include-private",
        action="store_true",
        help="Include private members"
    )
    
    # Project initialization
    init_parser = subparsers.add_parser(
        "init",
        help="Initialize new project"
    )
    init_parser.add_argument(
        "--type", "-t",
        choices=["python", "javascript", "rust", "go", "generic"],
        required=True,
        help="Project type"
    )
    init_parser.add_argument(
        "--name", "-n",
        required=True,
        help="Project name"
    )
    init_parser.add_argument(
        "--path", "-p",
        help="Project directory (default: current directory)"
    )
    
    # Termux optimization
    optimize_parser = subparsers.add_parser(
        "optimize",
        help="Optimize for Termux environment"
    )
    optimize_parser.add_argument(
        "--memory",
        type=int,
        help="Memory limit in MB"
    )
    optimize_parser.add_argument(
        "--cache-size",
        type=int,
        help="Cache size limit in MB"
    )
    
    # Version info
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )
    
    return parser


async def main():
    """Main entry point."""
    parser = setup_parser()
    args = parser.parse_args()
    
    # Handle no arguments - start interactive mode
    if len(sys.argv) == 1:
        args.command = "interactive"
        args.project_path = "."
    
    # Setup configuration
    config = Config(
        api_key=args.api_key,
        model=args.model,
        base_url=args.base_url,
        termux_mode=args.termux,
        verbose=args.verbose
    )
    
    # Initialize Termux optimizer if needed
    termux_optimizer = None
    if args.termux or os.environ.get("TERMUX_VERSION"):
        termux_optimizer = TermuxOptimizer(config)
        await termux_optimizer.optimize()
    
    # Initialize assistant
    assistant = CodestralAssistant(config)
    
    # Setup tools
    tools = {
        "file_ops": FileOperationsTool(assistant),
        "code_analysis": CodeAnalysisTool(assistant),
        "git_ops": GitOperationsTool(assistant),
        "project_manager": ProjectManagerTool(assistant)
    }
    
    # Route to appropriate command handler
    try:
        if args.command == "interactive":
            await interactive_mode(assistant, tools, args.project_path, termux_optimizer)
        elif args.command == "ask":
            await ask_command(assistant, tools, args)
        elif args.command == "search":
            await search_command(assistant, tools, args)
        elif args.command == "analyze":
            await analyze_command(assistant, tools, args)
        elif args.command == "refactor":
            await refactor_command(assistant, tools, args)
        elif args.command == "doc":
            await doc_command(assistant, tools, args)
        elif args.command == "init":
            await init_command(assistant, tools, args)
        elif args.command == "optimize":
            await optimize_command(termux_optimizer, args)
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        if args.verbose:
            import traceback
            traceback.print_exc()
        else:
            print(f"❌ Error: {e}")
        sys.exit(1)


async def interactive_mode(assistant, tools, project_path, termux_optimizer):
    """Start interactive conversational mode."""
    console = ConsoleInterface(assistant, termux_optimizer)
    await console.start_interactive_session(project_path, tools)


async def ask_command(assistant, tools, args):
    """Handle ask command."""
    result = await tools["code_analysis"].ask_question(
        question=args.question,
        file_path=args.file,
        directory_path=args.path,
        context_lines=args.context_lines
    )
    print(result)


async def search_command(assistant, tools, args):
    """Handle search command."""
    results = await tools["code_analysis"].search_codebase(
        query=args.query,
        search_type=args.type,
        directory_path=args.path,
        use_regex=args.regex
    )
    
    if results:
        for result in results:
            print(f"📁 {result['file']}:{result['line']}")
            print(f"   {result['content']}")
            print()
    else:
        print("🔍 No results found.")


async def analyze_command(assistant, tools, args):
    """Handle analyze command."""
    report = await tools["code_analysis"].analyze_code(
        path=args.path,
        report_type=args.report
    )
    
    if args.output:
        with open(args.output, 'w') as f:
            f.write(report)
        print(f"📊 Analysis report saved to {args.output}")
    else:
        print(report)


async def refactor_command(assistant, tools, args):
    """Handle refactor command."""
    if args.pattern == "analyze":
        suggestions = await tools["code_analysis"].suggest_refactoring(args.file)
        print("💡 Refactoring suggestions:")
        print(suggestions)
    else:
        result = await tools["file_ops"].refactor_code(
            file_path=args.file,
            pattern=args.pattern,
            replacement=args.replacement,
            dry_run=args.dry_run,
            backup=args.backup
        )
        print(result)


async def doc_command(assistant, tools, args):
    """Handle doc command."""
    doc = await tools["code_analysis"].generate_documentation(
        path=args.path,
        format_type=args.format,
        include_private=args.include_private
    )
    
    if args.output:
        with open(args.output, 'w') as f:
            f.write(doc)
        print(f"📚 Documentation saved to {args.output}")
    else:
        print(doc)


async def init_command(assistant, tools, args):
    """Handle init command."""
    result = await tools["project_manager"].create_project(
        project_type=args.type,
        project_name=args.name,
        project_path=args.path
    )
    print(result)


async def optimize_command(termux_optimizer, args):
    """Handle optimize command."""
    if not termux_optimizer:
        print("❌ Termux optimizer not available")
        return
    
    if args.memory:
        await termux_optimizer.set_memory_limit(args.memory)
    if args.cache_size:
        await termux_optimizer.set_cache_size(args.cache_size)
    
    print("✅ Termux optimization completed")


if __name__ == "__main__":
    asyncio.run(main())