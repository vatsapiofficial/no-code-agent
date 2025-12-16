"""
File operations tool for Codestral Assistant.
"""

import os
import shutil
import difflib
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import asyncio
import re

from codestral_assistantcore.assistant import CodestralAssistant


class FileOperationsTool:
    """Tool for file and directory operations."""
    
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
            '.rb': 'ruby',
            '.swift': 'swift',
            '.kt': 'kotlin',
            '.scala': 'scala'
        }
    
    async def read_file(self, file_path: str, encoding: str = 'utf-8') -> str:
        """Read file contents."""
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except Exception as e:
            raise Exception(f"Error reading file {file_path}: {e}")
    
    async def write_file(self, file_path: str, content: str, encoding: str = 'utf-8') -> bool:
        """Write content to file."""
        try:
            # Create directory if it doesn't exist
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding=encoding) as f:
                f.write(content)
            return True
        except Exception as e:
            raise Exception(f"Error writing file {file_path}: {e}")
    
    async def list_files(
        self,
        directory: str,
        recursive: bool = True,
        include_hidden: bool = False,
        file_patterns: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None
    ) -> List[Dict[str, str]]:
        """List files in directory with metadata."""
        try:
            path = Path(directory)
            if not path.exists():
                raise Exception(f"Directory {directory} does not exist")
            
            files = []
            
            for file_path in path.rglob('*'):
                if file_path.is_file():
                    # Skip hidden files if not included
                    if not include_hidden and file_path.name.startswith('.'):
                        continue
                    
                    # Check file patterns
                    if file_patterns:
                        if not any(file_path.match(pattern) for pattern in file_patterns):
                            continue
                    
                    # Check exclude patterns
                    if exclude_patterns:
                        if any(file_path.match(pattern) for pattern in exclude_patterns):
                            continue
                    
                    # Get file info
                    stat = file_path.stat()
                    rel_path = str(file_path.relative_to(path))
                    
                    files.append({
                        'path': rel_path,
                        'full_path': str(file_path),
                        'size': stat.st_size,
                        'modified': stat.st_mtime,
                        'extension': file_path.suffix.lower(),
                        'language': self.supported_languages.get(file_path.suffix.lower())
                    })
            
            return sorted(files, key=lambda x: x['path'])
            
        except Exception as e:
            raise Exception(f"Error listing files in {directory}: {e}")
    
    async def find_files(
        self,
        directory: str,
        query: str,
        search_type: str = 'name',  # name, content, regex
        case_sensitive: bool = False
    ) -> List[Dict[str, str]]:
        """Find files by name or content."""
        try:
            files = await self.list_files(directory)
            results = []
            
            for file_info in files:
                file_path = file_info['full_path']
                
                if search_type == 'name':
                    if self._matches_query(file_info['path'], query, case_sensitive):
                        results.append(file_info)
                
                elif search_type == 'content':
                    try:
                        content = await self.read_file(file_path)
                        if query in content if case_sensitive else query.lower() in content.lower():
                            results.append(file_info)
                    except:
                        continue  # Skip files that can't be read
                
                elif search_type == 'regex':
                    try:
                        content = await self.read_file(file_path)
                        if re.search(query, content, re.IGNORECASE if not case_sensitive else 0):
                            results.append(file_info)
                    except:
                        continue
            
            return results
            
        except Exception as e:
            raise Exception(f"Error searching files in {directory}: {e}")
    
    async def backup_file(self, file_path: str, backup_extension: str = '.backup') -> str:
        """Create backup of file."""
        backup_path = f"{file_path}{backup_extension}"
        
        try:
            shutil.copy2(file_path, backup_path)
            return backup_path
        except Exception as e:
            raise Exception(f"Error creating backup of {file_path}: {e}")
    
    async def refactor_code(
        self,
        file_path: str,
        pattern: str,
        replacement: str,
        dry_run: bool = False,
        backup: bool = False,
        use_ai: bool = False
    ) -> str:
        """Refactor code in file."""
        try:
            # Read original file
            original_content = await self.read_file(file_path)
            
            if use_ai:
                # Use AI for refactoring
                refactored_content = await self.assistant.refactor_code(
                    code=original_content,
                    file_path=file_path,
                    refactoring_type="general",
                    additional_context=f"Replace pattern '{pattern}' with '{replacement}'"
                )
            else:
                # Simple string replacement
                refactored_content = original_content.replace(pattern, replacement)
            
            # Create backup if requested
            backup_path = None
            if backup and not dry_run:
                backup_path = await self.backup_file(file_path)
            
            if not dry_run:
                await self.write_file(file_path, refactored_content)
            
            # Generate diff for comparison
            diff = list(difflib.unified_diff(
                original_content.splitlines(keepends=True),
                refactored_content.splitlines(keepends=True),
                fromfile=file_path,
                tofile=file_path,
                lineterm=''
            ))
            
            result = f"📝 Refactoring completed for {file_path}\n"
            
            if backup_path:
                result += f"💾 Backup created: {backup_path}\n"
            
            if diff:
                result += "\n📊 Changes:\n" + ''.join(diff)
            else:
                result += "ℹ️ No changes made (pattern not found or identical content)"
            
            return result
            
        except Exception as e:
            raise Exception(f"Error refactoring {file_path}: {e}")
    
    async def create_file_from_template(
        self,
        file_path: str,
        template: str,
        variables: Dict[str, str],
        encoding: str = 'utf-8'
    ) -> bool:
        """Create file from template with variable substitution."""
        try:
            # Replace variables in template
            content = template
            for key, value in variables.items():
                placeholder = f"{{{{{key}}}}}"
                content = content.replace(placeholder, str(value))
            
            return await self.write_file(file_path, content, encoding)
            
        except Exception as e:
            raise Exception(f"Error creating file from template {file_path}: {e}")
    
    async def get_file_info(self, file_path: str) -> Dict[str, any]:
        """Get detailed file information."""
        try:
            path = Path(file_path)
            if not path.exists():
                raise Exception(f"File {file_path} does not exist")
            
            stat = path.stat()
            
            info = {
                'path': str(path),
                'name': path.name,
                'extension': path.suffix.lower(),
                'size': stat.st_size,
                'size_human': self._format_size(stat.st_size),
                'created': stat.st_ctime,
                'modified': stat.st_mtime,
                'accessed': stat.st_atime,
                'is_file': path.is_file(),
                'is_dir': path.is_dir(),
                'is_symlink': path.is_symlink(),
                'permissions': oct(stat.st_mode)[-3:],
                'language': self.supported_languages.get(path.suffix.lower())
            }
            
            return info
            
        except Exception as e:
            raise Exception(f"Error getting file info for {file_path}: {e}")
    
    async def search_in_file(
        self,
        file_path: str,
        query: str,
        use_regex: bool = False,
        case_sensitive: bool = False,
        line_numbers: bool = True
    ) -> List[Dict[str, str]]:
        """Search for text within a specific file."""
        try:
            content = await self.read_file(file_path)
            lines = content.splitlines()
            results = []
            
            if use_regex:
                flags = 0 if case_sensitive else re.IGNORECASE
                pattern = re.compile(query, flags)
                
                for i, line in enumerate(lines, 1):
                    if pattern.search(line):
                        results.append({
                            'line': i,
                            'content': line,
                            'match': pattern.search(line).group() if pattern.search(line) else ''
                        })
            else:
                query_lower = query.lower() if not case_sensitive else query
                
                for i, line in enumerate(lines, 1):
                    line_lower = line.lower() if not case_sensitive else line
                    if query_lower in line_lower:
                        results.append({
                            'line': i,
                            'content': line,
                            'match': query
                        })
            
            return results
            
        except Exception as e:
            raise Exception(f"Error searching in {file_path}: {e}")
    
    def _matches_query(self, text: str, query: str, case_sensitive: bool) -> bool:
        """Check if text matches query."""
        if case_sensitive:
            return query in text
        else:
            return query.lower() in text.lower()
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"