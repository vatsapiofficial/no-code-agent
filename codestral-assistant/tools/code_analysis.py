"""
Code analysis tool for Codestral Assistant.
"""

import ast
import re
from pathlib import Path
from typing import List, Dict, Optional, Any, Tuple
import asyncio
import json
from collections import defaultdict, Counter

from codestral_assistantcore.assistant import CodestralAssistant


class CodeAnalysisTool:
    """Tool for analyzing code quality and structure."""
    
    def __init__(self, assistant: CodestralAssistant):
        self.assistant = assistant
        self.supported_languages = {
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
            '.rb': 'ruby'
        }
    
    async def analyze_code(
        self,
        path: str,
        report_type: str = "summary"
    ) -> str:
        """Analyze code and generate report."""
        try:
            files = await self._collect_code_files(path)
            if not files:
                return "No code files found to analyze."
            
            analysis_results = {}
            
            for file_info in files:
                try:
                    file_analysis = await self._analyze_single_file(
                        file_info['path'],
                        file_info['content']
                    )
                    analysis_results[file_info['relative_path']] = file_analysis
                except Exception as e:
                    analysis_results[file_info['relative_path']] = {
                        'error': str(e),
                        'language': file_info.get('language'),
                        'size': file_info.get('size', 0)
                    }
            
            # Generate different types of reports
            if report_type == "summary":
                return await self._generate_summary_report(analysis_results)
            elif report_type == "detailed":
                return await self._generate_detailed_report(analysis_results)
            elif report_type == "quality":
                return await self._generate_quality_report(analysis_results)
            elif report_type == "complexity":
                return await self._generate_complexity_report(analysis_results)
            elif report_type == "security":
                return await self._generate_security_report(analysis_results)
            else:
                return await self._generate_summary_report(analysis_results)
                
        except Exception as e:
            raise Exception(f"Error analyzing code at {path}: {e}")
    
    async def ask_question(
        self,
        question: str,
        file_path: Optional[str] = None,
        directory_path: Optional[str] = None,
        context_lines: int = 5
    ) -> str:
        """Ask a question about code with context."""
        try:
            context_code = ""
            
            if file_path:
                # Analyze specific file
                content = await self._read_file_safe(file_path)
                if content:
                    context_code = await self._get_context_snippet(
                        content, 
                        context_lines,
                        file_path
                    )
            
            elif directory_path:
                # Analyze directory - get representative files
                files = await self._collect_code_files(directory_path)
                if files:
                    # Take first few files as context
                    selected_files = files[:3]
                    context_parts = []
                    
                    for file_info in selected_files:
                        context_parts.append(
                            f"File: {file_info['relative_path']}\n"
                            f"```\n{file_info['content'][:1000]}...\n```\n"
                        )
                    
                    context_code = "\n".join(context_parts)
            
            if not context_code:
                return "No code context available to analyze. Please specify a file or directory."
            
            # Use AI to answer the question
            prompt = f"""
            Based on the following code context, please answer this question:
            
            Question: {question}
            
            Code Context:
            {context_code}
            
            Please provide a clear, detailed answer based on the code shown above.
            """
            
            messages = [
                {"role": "system", "content": "You are a senior software engineer helping to analyze and understand code. Provide accurate, helpful answers based on the code provided."},
                {"role": "user", "content": prompt}
            ]
            
            return await self.assistant.chat(messages, temperature=0.1)
            
        except Exception as e:
            raise Exception(f"Error answering question: {e}")
    
    async def search_codebase(
        self,
        query: str,
        search_type: Optional[str] = None,
        directory_path: Optional[str] = None,
        use_regex: bool = False
    ) -> List[Dict[str, str]]:
        """Search for specific patterns in codebase."""
        try:
            files = await self._collect_code_files(directory_path or ".")
            results = []
            
            for file_info in files:
                try:
                    matches = await self._search_in_content(
                        file_info['content'],
                        query,
                        use_regex,
                        file_info['relative_path']
                    )
                    results.extend(matches)
                except Exception:
                    continue  # Skip files that can't be processed
            
            return results[:50]  # Limit results
            
        except Exception as e:
            raise Exception(f"Error searching codebase: {e}")
    
    async def suggest_refactoring(
        self,
        file_path: str
    ) -> str:
        """Get AI suggestions for refactoring code."""
        try:
            content = await self._read_file_safe(file_path)
            if not content:
                return f"Could not read file: {file_path}"
            
            # Use AI to suggest improvements
            suggestions = await self.assistant.suggest_improvements(
                code=content,
                file_path=file_path,
                improvement_type="general"
            )
            
            return suggestions
            
        except Exception as e:
            raise Exception(f"Error generating refactoring suggestions: {e}")
    
    async def generate_documentation(
        self,
        path: str,
        format_type: str = "markdown",
        include_private: bool = False
    ) -> str:
        """Generate documentation for code."""
        try:
            files = await self._collect_code_files(path)
            if not files:
                return "No code files found to document."
            
            documentation_parts = []
            
            for file_info in files:
                try:
                    doc = await self.assistant.generate_documentation(
                        code=file_info['content'],
                        file_path=file_info['relative_path'],
                        format_type=format_type
                    )
                    documentation_parts.append(doc)
                except Exception as e:
                    documentation_parts.append(
                        f"## {file_info['relative_path']}\n\nError generating documentation: {e}\n"
                    )
            
            return "\n\n".join(documentation_parts)
            
        except Exception as e:
            raise Exception(f"Error generating documentation: {e}")
    
    async def _collect_code_files(
        self,
        path: str,
        max_size: int = 1024 * 1024  # 1MB
    ) -> List[Dict[str, Any]]:
        """Collect code files from path."""
        try:
            path_obj = Path(path)
            if not path_obj.exists():
                raise Exception(f"Path does not exist: {path}")
            
            files = []
            
            if path_obj.is_file():
                # Single file
                if self._is_code_file(path_obj):
                    content = await self._read_file_safe(path_obj)
                    if content:
                        files.append({
                            'path': path_obj,
                            'relative_path': path_obj.name,
                            'content': content,
                            'size': len(content),
                            'language': self._get_language(path_obj)
                        })
            else:
                # Directory
                for file_path in path_obj.rglob('*'):
                    if (file_path.is_file() and 
                        self._is_code_file(file_path) and
                        file_path.stat().st_size <= max_size):
                        
                        content = await self._read_file_safe(file_path)
                        if content:
                            files.append({
                                'path': file_path,
                                'relative_path': str(file_path.relative_to(path_obj)),
                                'content': content,
                                'size': len(content),
                                'language': self._get_language(file_path)
                            })
            
            return sorted(files, key=lambda x: x['relative_path'])
            
        except Exception as e:
            raise Exception(f"Error collecting code files: {e}")
    
    async def _analyze_single_file(
        self,
        file_path: str,
        content: str
    ) -> Dict[str, Any]:
        """Analyze a single file."""
        language = self._get_language_from_path(file_path)
        
        analysis = {
            'language': language,
            'size': len(content),
            'lines': len(content.splitlines()),
            'functions': [],
            'classes': [],
            'imports': [],
            'comments': 0,
            'complexity': 0
        }
        
        try:
            if language == 'python':
                analysis = await self._analyze_python_file(content, analysis)
            elif language in ['javascript', 'typescript']:
                analysis = await self._analyze_js_file(content, analysis)
            
            # Count comments
            analysis['comments'] = self._count_comments(content, language)
            
        except Exception as e:
            analysis['error'] = str(e)
        
        return analysis
    
    async def _analyze_python_file(self, content: str, analysis: Dict) -> Dict:
        """Analyze Python file using AST."""
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    analysis['functions'].append({
                        'name': node.name,
                        'line': node.lineno,
                        'args': len(node.args.args),
                        'is_async': isinstance(node, ast.AsyncFunctionDef)
                    })
                elif isinstance(node, ast.ClassDef):
                    analysis['classes'].append({
                        'name': node.name,
                        'line': node.lineno,
                        'bases': [base.id if isinstance(base, ast.Name) else 'Unknown' 
                                for base in node.bases]
                    })
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            analysis['imports'].append(alias.name)
                    else:
                        analysis['imports'].append(node.module or 'Unknown')
            
            # Simple complexity metric
            analysis['complexity'] = len([
                node for node in ast.walk(tree) 
                if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.With))
            ])
            
        except SyntaxError as e:
            analysis['syntax_error'] = str(e)
        
        return analysis
    
    async def _analyze_js_file(self, content: str, analysis: Dict) -> Dict:
        """Analyze JavaScript/TypeScript file using regex."""
        try:
            # Find functions
            func_pattern = r'(?:function\s+(\w+)|const\s+(\w+)\s*=|(\w+)\s*=>)'
            functions = re.findall(func_pattern, content)
            analysis['functions'] = [
                {'name': f[0] or f[1] or f[2], 'line': content[:content.find(f[0] or f[1] or f[2])].count('\n') + 1}
                for f in functions if any(f)
            ]
            
            # Find classes
            class_pattern = r'class\s+(\w+)'
            classes = re.findall(class_pattern, content)
            analysis['classes'] = [
                {'name': cls, 'line': content.find(cls)}
                for cls in classes
            ]
            
            # Find imports
            import_pattern = r'(?:import|require)\s+.*?[\'"]([^\'"]+)[\'"]'
            imports = re.findall(import_pattern, content)
            analysis['imports'] = imports
            
            # Simple complexity
            analysis['complexity'] = content.count('if') + content.count('for') + content.count('while')
            
        except Exception as e:
            analysis['js_analysis_error'] = str(e)
        
        return analysis
    
    async def _generate_summary_report(self, analysis_results: Dict) -> str:
        """Generate summary analysis report."""
        total_files = len(analysis_results)
        total_lines = sum(r.get('lines', 0) for r in analysis_results.values() if 'error' not in r)
        total_functions = sum(len(r.get('functions', [])) for r in analysis_results.values() if 'error' not in r)
        total_classes = sum(len(r.get('classes', [])) for r in analysis_results.values() if 'error' not in r)
        
        languages = Counter(r.get('language') for r in analysis_results.values() if r.get('language'))
        
        report = f"""# Code Analysis Summary

## Overview
- **Total Files**: {total_files}
- **Total Lines**: {total_lines:,}
- **Total Functions**: {total_functions}
- **Total Classes**: {total_classes}

## Languages
"""
        
        for lang, count in languages.most_common():
            report += f"- **{lang}**: {count} files\n"
        
        report += "\n## Files Overview\n"
        
        for file_path, analysis in analysis_results.items():
            if 'error' in analysis:
                report += f"- **{file_path}**: ❌ Error - {analysis['error']}\n"
            else:
                lines = analysis.get('lines', 0)
                funcs = len(analysis.get('functions', []))
                classes = len(analysis.get('classes', []))
                report += f"- **{file_path}**: {lines} lines, {funcs} functions, {classes} classes\n"
        
        return report
    
    async def _generate_detailed_report(self, analysis_results: Dict) -> str:
        """Generate detailed analysis report."""
        report = "# Detailed Code Analysis\n\n"
        
        for file_path, analysis in analysis_results.items():
            report += f"## {file_path}\n\n"
            
            if 'error' in analysis:
                report += f"❌ **Error**: {analysis['error']}\n\n"
                continue
            
            # Basic info
            report += f"- **Language**: {analysis.get('language', 'Unknown')}\n"
            report += f"- **Size**: {analysis.get('size', 0):,} bytes\n"
            report += f"- **Lines**: {analysis.get('lines', 0):,}\n"
            report += f"- **Comments**: {analysis.get('comments', 0)}\n"
            report += f"- **Complexity**: {analysis.get('complexity', 0)}\n\n"
            
            # Functions
            if analysis.get('functions'):
                report += "### Functions\n"
                for func in analysis['functions']:
                    args = func.get('args', 0)
                    is_async = " (async)" if func.get('is_async') else ""
                    report += f"- `{func['name']}({args} args)` at line {func.get('line', '?')}{is_async}\n"
                report += "\n"
            
            # Classes
            if analysis.get('classes'):
                report += "### Classes\n"
                for cls in analysis['classes']:
                    bases = f"({', '.join(cls.get('bases', []))})" if cls.get('bases') else ""
                    report += f"- `{cls['name']}{bases}` at line {cls.get('line', '?')}\n"
                report += "\n"
            
            # Imports
            if analysis.get('imports'):
                report += "### Imports\n"
                for imp in set(analysis['imports'][:10]):  # Limit to first 10
                    report += f"- {imp}\n"
                if len(analysis['imports']) > 10:
                    report += f"- ... and {len(analysis['imports']) - 10} more\n"
                report += "\n"
        
        return report
    
    async def _generate_quality_report(self, analysis_results: Dict) -> str:
        """Generate code quality report."""
        report = "# Code Quality Report\n\n"
        
        for file_path, analysis in analysis_results.items():
            if 'error' in analysis:
                continue
                
            quality_score = await self._calculate_quality_score(analysis)
            report += f"## {file_path}\n"
            report += f"**Quality Score**: {quality_score}/100\n\n"
            
            # Get AI quality assessment
            try:
                ai_assessment = await self.assistant.analyze_code(
                    code=analysis.get('content', ''),
                    file_path=file_path,
                    question="What is the code quality and what improvements would you suggest?"
                )
                report += f"**AI Assessment**:\n{ai_assessment}\n\n"
            except:
                report += "**AI Assessment**: Not available\n\n"
        
        return report
    
    async def _generate_complexity_report(self, analysis_results: Dict) -> str:
        """Generate complexity analysis report."""
        report = "# Code Complexity Report\n\n"
        
        complexity_data = []
        for file_path, analysis in analysis_results.items():
            if 'error' not in analysis:
                complexity_data.append({
                    'file': file_path,
                    'complexity': analysis.get('complexity', 0),
                    'lines': analysis.get('lines', 0),
                    'functions': len(analysis.get('functions', []))
                })
        
        # Sort by complexity
        complexity_data.sort(key=lambda x: x['complexity'], reverse=True)
        
        report += "## Most Complex Files\n"
        for item in complexity_data[:10]:
            complexity_ratio = item['complexity'] / max(item['lines'], 1) * 100
            report += f"- **{item['file']}**: {item['complexity']} complexity ({complexity_ratio:.1f}%)\n"
        
        report += "\n## Complexity Analysis\n"
        total_complexity = sum(item['complexity'] for item in complexity_data)
        avg_complexity = total_complexity / len(complexity_data) if complexity_data else 0
        
        report += f"- **Total Complexity**: {total_complexity}\n"
        report += f"- **Average Complexity**: {avg_complexity:.1f}\n"
        report += f"- **High Complexity Files**: {len([x for x in complexity_data if x['complexity'] > avg_complexity * 2])}\n"
        
        return report
    
    async def _generate_security_report(self, analysis_results: Dict) -> str:
        """Generate security analysis report."""
        report = "# Security Analysis Report\n\n"
        
        security_issues = []
        
        for file_path, analysis in analysis_results.items():
            if 'error' in analysis:
                continue
            
            # Use AI to find security issues
            try:
                security_assessment = await self.assistant.find_issues(
                    code=analysis.get('content', ''),
                    file_path=file_path,
                    issue_types=['security', 'vulnerability']
                )
                
                if 'No security issues found' not in security_assessment:
                    security_issues.append({
                        'file': file_path,
                        'issues': security_assessment
                    })
            except:
                continue
        
        if security_issues:
            report += "## ⚠️ Security Issues Found\n\n"
            for issue in security_issues:
                report += f"### {issue['file']}\n{issue['issues']}\n\n"
        else:
            report += "## ✅ No Security Issues Detected\n\n"
        
        return report
    
    async def _calculate_quality_score(self, analysis: Dict) -> int:
        """Calculate a simple quality score (0-100)."""
        score = 100
        
        # Deduct for syntax errors
        if 'syntax_error' in analysis:
            score -= 50
        
        # Deduct for high complexity
        complexity = analysis.get('complexity', 0)
        lines = analysis.get('lines', 1)
        if lines > 0:
            complexity_ratio = complexity / lines
            if complexity_ratio > 0.1:  # More than 10% of lines are complex
                score -= 20
        
        # Deduct for missing documentation (no comments in large files)
        lines = analysis.get('lines', 0)
        comments = analysis.get('comments', 0)
        if lines > 50 and comments < lines * 0.1:  # Less than 10% comments in large files
            score -= 15
        
        return max(0, score)
    
    def _is_code_file(self, path: Path) -> bool:
        """Check if file is a code file."""
        return path.suffix.lower() in self.supported_languages
    
    def _get_language(self, path: Path) -> Optional[str]:
        """Get programming language from file extension."""
        return self.supported_languages.get(path.suffix.lower())
    
    def _get_language_from_path(self, file_path: str) -> Optional[str]:
        """Get programming language from file path."""
        return self.supported_languages.get(Path(file_path).suffix.lower())
    
    async def _read_file_safe(self, file_path) -> Optional[str]:
        """Safely read file content."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except:
            return None
    
    async def _get_context_snippet(
        self,
        content: str,
        context_lines: int,
        file_path: str
    ) -> str:
        """Get a context snippet from file content."""
        lines = content.splitlines()
        if len(lines) <= context_lines * 2:
            return f"File: {file_path}\n```\n{content}\n```"
        
        # Take first and last parts
        first_part = '\n'.join(lines[:context_lines])
        last_part = '\n'.join(lines[-context_lines:])
        
        return f"File: {file_path}\n```\n{first_part}\n...\n{last_part}\n```"
    
    async def _search_in_content(
        self,
        content: str,
        query: str,
        use_regex: bool,
        file_path: str
    ) -> List[Dict[str, str]]:
        """Search for matches in content."""
        results = []
        lines = content.splitlines()
        
        if use_regex:
            try:
                pattern = re.compile(query, re.IGNORECASE)
                for i, line in enumerate(lines, 1):
                    if pattern.search(line):
                        results.append({
                            'file': file_path,
                            'line': i,
                            'content': line.strip(),
                            'match': pattern.search(line).group() if pattern.search(line) else ''
                        })
            except re.error:
                pass
        else:
            query_lower = query.lower()
            for i, line in enumerate(lines, 1):
                if query_lower in line.lower():
                    results.append({
                        'file': file_path,
                        'line': i,
                        'content': line.strip(),
                        'match': query
                    })
        
        return results
    
    def _count_comments(self, content: str, language: Optional[str]) -> int:
        """Count comment lines."""
        if not language:
            return 0
        
        lines = content.splitlines()
        comment_patterns = {
            'python': ['#'],
            'javascript': ['//', '/*', '*'],
            'java': ['//', '/*', '*'],
            'cpp': ['//', '/*', '*'],
            'c': ['//', '/*', '*']
        }
        
        patterns = comment_patterns.get(language, [])
        comment_count = 0
        
        for line in lines:
            line = line.strip()
            for pattern in patterns:
                if line.startswith(pattern):
                    comment_count += 1
                    break
        
        return comment_count