"""
Console interface for Codestral Assistant interactive mode.
"""

import asyncio
import os
import sys
from typing import Dict, List, Optional, Any
import readline
from pathlib import Path

from codestral_assistantcore.assistant import CodestralAssistant
from codestral_assistantutils.termux import TermuxOptimizer


class ConsoleInterface:
    """Interactive console interface for Codestral Assistant."""
    
    def __init__(self, assistant: CodestralAssistant, termux_optimizer: Optional[TermuxOptimizer] = None):
        self.assistant = assistant
        self.termux_optimizer = termux_optimizer
        self.project_path = None
        self.tools = {}
        self.command_history = []
        self.session_active = True
        
        # Setup readline for better terminal experience
        self._setup_readline()
    
    def _setup_readline(self):
        """Setup readline for command history and tab completion."""
        try:
            # Enable history
            histfile = os.path.join(os.path.expanduser("~"), ".codestral_history")
            try:
                readline.read_history_file(histfile)
            except FileNotFoundError:
                pass
            
            # Setup tab completion
            readline.set_completer(self._complete_command)
            readline.parse_and_bind("tab: complete")
            
            # Set history length
            readline.set_history_length(1000)
            
        except Exception:
            # Fallback if readline is not available
            pass
    
    async def start_interactive_session(self, project_path: str, tools: Dict):
        """Start interactive console session."""
        self.project_path = project_path
        self.tools = tools
        
        # Print welcome message
        self._print_welcome()
        
        # Main interaction loop
        while self.session_active:
            try:
                # Get user input
                user_input = await self._get_user_input()
                
                if not user_input:
                    continue
                
                # Process command
                await self._process_command(user_input)
                
            except KeyboardInterrupt:
                print("\n👋 Session interrupted. Type 'quit' or 'exit' to exit gracefully.")
            except EOFError:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                continue
        
        # Cleanup
        self._cleanup()
    
    def _print_welcome(self):
        """Print welcome message."""
        welcome = """
🤖 Codestral Assistant - Interactive Mode

Type 'help' for available commands or ask questions directly!

Examples:
  • What does this function do? --file main.py
  • Analyze the codebase for issues
  • Create a new function to handle user authentication
  • Search for 'TODO' comments
  • Generate documentation for this project

Commands:
  help          - Show this help
  quit/exit     - Exit the session
  clear         - Clear the screen
  context       - Show current context
  tools         - List available tools
        """
        
        print(welcome)
        
        if self.termux_optimizer and self.termux_optimizer.is_termux:
            print("📱 Termux mode detected - optimizations enabled")
        
        if self.project_path:
            print(f"📁 Working directory: {os.path.abspath(self.project_path)}")
        
        print()
    
    async def _get_user_input(self) -> Optional[str]:
        """Get user input with proper prompt."""
        try:
            prompt = "❓ Codestral> "
            
            if self.termux_optimizer and self.termux_optimizer.is_termux:
                prompt = "❓ "
            
            user_input = input(prompt).strip()
            
            # Add to history
            self.command_history.append(user_input)
            
            return user_input
            
        except (KeyboardInterrupt, EOFError):
            return None
    
    async def _process_command(self, user_input: str):
        """Process user command."""
        # Parse command
        parts = user_input.split()
        if not parts:
            return
        
        command = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        # Handle built-in commands
        if command in ['quit', 'exit']:
            self.session_active = False
            return
        
        elif command == 'help':
            await self._show_help()
            return
        
        elif command == 'clear':
            os.system('clear' if os.name == 'posix' else 'cls')
            return
        
        elif command == 'context':
            await self._show_context()
            return
        
        elif command == 'tools':
            await self._show_tools()
            return
        
        # Handle AI queries
        await self._handle_ai_query(user_input)
    
    async def _show_help(self):
        """Show help information."""
        help_text = """
🤖 Codestral Assistant Help

📝 Direct Questions:
  You can ask questions directly about your code:
  • "What does this function do?" --file filename.py
  • "Find all TODO comments in the project"
  • "Explain how this class works" --file filename.py

🔍 Search Commands:
  • search <query>              - Search for text in codebase
  • search functions <pattern>  - Find functions matching pattern
  • search classes <pattern>    - Find classes matching pattern

📊 Analysis Commands:
  • analyze                     - Analyze current directory
  • analyze <path>              - Analyze specific path
  • analyze --quality           - Code quality analysis
  • analyze --security          - Security analysis

🛠️  Tool Commands:
  • tools                       - List available tools
  • context                     - Show current project context
  • clear                       - Clear screen

🗂️  Project Commands:
  • init python <name>          - Create Python project
  • init javascript <name>      - Create JavaScript project
  • init rust <name>            - Create Rust project

🚀 Git Commands:
  • git status                  - Show git status
  • git commit <message>        - Commit changes
  • git push                    - Push to remote

💬 General Commands:
  • quit/exit                   - Exit session
  • help                        - Show this help

🎯 AI-Powered Features:
  • Ask anything about your code
  • Get code explanations and suggestions
  • Generate documentation
  • Refactor suggestions
  • Bug detection and fixes
        """
        
        print(help_text)
    
    async def _show_context(self):
        """Show current context information."""
        context_info = f"""
📁 Project Context:
  Directory: {os.path.abspath(self.project_path) if self.project_path else "Not set"}
  Working Directory: {os.getcwd()}
  
🛠️  Available Tools: {', '.join(self.tools.keys())}
  
📊 System Info:"""
        
        if self.termux_optimizer:
            termux_info = self.termux_optimizer.get_termux_info()
            context_info += f"""
  Termux: {termux_info.get('termux', False)}
  Memory: {termux_info.get('memory_available_mb', 'N/A')}MB available"""
        
        print(context_info)
    
    async def _show_tools(self):
        """Show available tools."""
        tools_info = """
🛠️  Available Tools:

📁 File Operations:
  • read_file, write_file, list_files
  • search_in_file, find_files
  • backup_file, refactor_code

🔍 Code Analysis:
  • analyze_code, ask_question
  • search_codebase, suggest_refactoring
  • generate_documentation

🗂️  Git Operations:
  • git status, git commit, git push
  • get_repository_status, create_branch
  • analyze_git_history

🏗️  Project Management:
  • create_project, analyze_project_structure
  • suggest_project_improvements

📱 Termux Optimization:
  • memory optimization, cache management
  • performance tuning, resource monitoring
        """
        
        print(tools_info)
    
    async def _handle_ai_query(self, user_input: str):
        """Handle AI-powered queries."""
        try:
            print("🤔 Thinking...")
            
            # Parse arguments
            args = self._parse_arguments(user_input)
            
            # Route to appropriate tool based on query type
            if any(keyword in user_input.lower() for keyword in ['search', 'find', 'lookup']):
                await self._handle_search_query(user_input, args)
            elif any(keyword in user_input.lower() for keyword in ['analyze', 'review', 'check']):
                await self._handle_analysis_query(user_input, args)
            elif any(keyword in user_input.lower() for keyword in ['create', 'generate', 'make']):
                await self._handle_creation_query(user_input, args)
            else:
                await self._handle_general_query(user_input, args)
                
        except Exception as e:
            print(f"❌ Error processing query: {e}")
    
    async def _handle_search_query(self, query: str, args: Dict):
        """Handle search-related queries."""
        search_query = args.get('query', query)
        file_path = args.get('file')
        search_type = args.get('type')
        
        if search_type:
            results = await self.tools["code_analysis"].search_codebase(
                query=search_query,
                search_type=search_type,
                directory_path=self.project_path
            )
        else:
            # General search
            results = await self.tools["code_analysis"].search_codebase(
                query=search_query,
                directory_path=self.project_path
            )
        
        if results:
            print(f"🔍 Found {len(results)} results:")
            for result in results[:10]:  # Limit to first 10
                print(f"  📁 {result['file']}:{result['line']}")
                print(f"     {result['content'][:100]}...")
                print()
        else:
            print("🔍 No results found.")
    
    async def _handle_analysis_query(self, query: str, args: Dict):
        """Handle analysis-related queries."""
        path = args.get('path', self.project_path or ".")
        report_type = args.get('report', 'summary')
        
        if 'quality' in query.lower():
            report_type = 'quality'
        elif 'security' in query.lower():
            report_type = 'security'
        elif 'complexity' in query.lower():
            report_type = 'complexity'
        
        analysis = await self.tools["code_analysis"].analyze_code(
            path=path,
            report_type=report_type
        )
        
        print(analysis)
    
    async def _handle_creation_query(self, query: str, args: Dict):
        """Handle creation/generation queries."""
        if 'documentation' in query.lower():
            path = args.get('path', self.project_path or ".")
            doc = await self.tools["code_analysis"].generate_documentation(
                path=path,
                format_type="markdown"
            )
            print("📚 Generated Documentation:")
            print(doc)
        else:
            # General AI query about code
            question = query
            await self._handle_general_query(question, args)
    
    async def _handle_general_query(self, query: str, args: Dict):
        """Handle general AI queries about code."""
        file_path = args.get('file')
        directory_path = args.get('path', self.project_path)
        context_lines = args.get('context_lines', 5)
        
        response = await self.tools["code_analysis"].ask_question(
            question=query,
            file_path=file_path,
            directory_path=directory_path,
            context_lines=context_lines
        )
        
        print(response)
    
    def _parse_arguments(self, query: str) -> Dict:
        """Parse command line arguments from query."""
        args = {}
        
        # Simple argument parsing
        parts = query.split()
        i = 0
        while i < len(parts):
            if parts[i].startswith('--'):
                key = parts[i][2:].replace('-', '_')
                if i + 1 < len(parts) and not parts[i + 1].startswith('--'):
                    args[key] = parts[i + 1]
                    i += 2
                else:
                    args[key] = True
                    i += 1
            elif parts[i].startswith('-'):
                key = parts[i][1:].replace('-', '_')
                if i + 1 < len(parts) and not parts[i + 1].startswith('-'):
                    args[key] = parts[i + 1]
                    i += 2
                else:
                    args[key] = True
                    i += 1
            else:
                if 'query' not in args:
                    args['query'] = ' '.join(parts[i:])
                break
                i += 1
        
        return args
    
    def _complete_command(self, text, state):
        """Command line completion function."""
        commands = [
            'help', 'quit', 'exit', 'clear', 'context', 'tools',
            'search', 'analyze', 'init', 'git'
        ]
        
        matches = [cmd for cmd in commands if cmd.startswith(text)]
        return matches[state] if state < len(matches) else None
    
    def _cleanup(self):
        """Cleanup resources."""
        try:
            # Save history
            histfile = os.path.join(os.path.expanduser("~"), ".codestral_history")
            readline.write_history_file(histfile)
        except Exception:
            pass
        
        print("👋 Session ended. Thank you for using Codestral Assistant!")