"""
Project management tool for Codestral Assistant.
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any
import asyncio
import os

from codestral_assistantcore.assistant import CodestralAssistant


class ProjectManagerTool:
    """Tool for project management and scaffolding."""
    
    def __init__(self, assistant: CodestralAssistant):
        self.assistant = assistant
    
    async def create_project(
        self,
        project_type: str,
        project_name: str,
        project_path: Optional[str] = None
    ) -> str:
        """Create a new project with appropriate structure."""
        try:
            if not project_path:
                project_path = f"./{project_name}"
            
            # Create project directory
            Path(project_path).mkdir(parents=True, exist_ok=True)
            
            # Generate project structure based on type
            if project_type == "python":
                return await self._create_python_project(project_name, project_path)
            elif project_type == "javascript":
                return await self._create_javascript_project(project_name, project_path)
            elif project_type == "rust":
                return await self._create_rust_project(project_name, project_path)
            elif project_type == "go":
                return await self._create_go_project(project_name, project_path)
            else:
                return await self._create_generic_project(project_name, project_path)
        except Exception as e:
            raise Exception(f"Error creating project: {e}")
    
    async def _create_python_project(self, name: str, path: str) -> str:
        """Create Python project structure."""
        files = {
            "README.md": f"# {name}\n\nA Python project created with Codestral Assistant.\n\n## Setup\n\n```bash\npip install -r requirements.txt\n```\n\n## Usage\n\n```bash\npython main.py\n```\n",
            "requirements.txt": "# Add your dependencies here\n",
            "main.py": f'#!/usr/bin/env python3\n"""Main entry point for {name}."""\n\ndef main():\n    """Main function."""\n    print("Hello from {name}!")\n\nif __name__ == "__main__":\n    main()\n',
            ".gitignore": self._get_python_gitignore(),
            "src/__init__.py": "# Source code package\n",
            "tests/__init__.py": "# Test package\n",
            "tests/test_main.py": f'"""Tests for {name}."""\n\ndef test_main():\n    """Test main function."""\n    assert True\n'
        }
        
        return await self._write_project_files(path, files)
    
    async def _create_javascript_project(self, name: str, path: str) -> str:
        """Create JavaScript project structure."""
        package_json = {
            "name": name,
            "version": "1.0.0",
            "description": f"A JavaScript project created with Codestral Assistant",
            "main": "index.js",
            "scripts": {
                "start": "node index.js",
                "test": "jest"
            },
            "dependencies": {},
            "devDependencies": {
                "jest": "^29.0.0"
            }
        }
        
        files = {
            "README.md": f"# {name}\n\nA JavaScript project created with Codestral Assistant.\n\n## Setup\n\n```bash\nnpm install\n```\n\n## Usage\n\n```bash\nnpm start\n```\n",
            "package.json": json.dumps(package_json, indent=2),
            "index.js": f'#!/usr/bin/env node\n/**\n * Main entry point for {name}\n */\n\nfunction main() {{\n    console.log("Hello from {name}!");\n}}\n\nif (require.main === module) {{\n    main();\n}}\n\nmodule.exports = {{ main }};\n',
            ".gitignore": self._get_js_gitignore(),
            "src/index.js": f'// Source code for {name}\n',
            "tests/index.test.js": f'// Tests for {name}\nconst {{ main }} = require(\'../index\');\n\ntest(\'main function\', () => {{\n    expect(main).toBeDefined();\n}});\n'
        }
        
        return await self._write_project_files(path, files)
    
    async def _create_rust_project(self, name: str, path: str) -> str:
        """Create Rust project structure."""
        cargo_toml = f"""[package]
name = "{name}"
version = "0.1.0"
edition = "2021"

[dependencies]
"""
        
        files = {
            "README.md": f"# {name}\n\nA Rust project created with Codestral Assistant.\n\n## Setup\n\n```bash\ncargo build\n```\n\n## Usage\n\n```bash\ncargo run\n```\n",
            "Cargo.toml": cargo_toml,
            "src/main.rs": f'//! Main module for {name}\n\nfn main() {{\n    println!("Hello from {name}!");\n}}\n',
            ".gitignore": self._get_rust_gitignore(),
            "tests/main_test.rs": f'#[cfg(test)]\nmod tests {{\n    #[test]\n    fn test_main() {{\n        // Test implementation\n        assert_eq!(2 + 2, 4);\n    }}\n}}\n'
        }
        
        return await self._write_project_files(path, files)
    
    async def _create_go_project(self, name: str, path: str) -> str:
        """Create Go project structure."""
        files = {
            "README.md": f"# {name}\n\nA Go project created with Codestral Assistant.\n\n## Setup\n\n```bash\ngo mod init {name}\ngo build\n```\n\n## Usage\n\n```bash\n./{name}\n```\n",
            "main.go": f'package main\n\nimport "fmt"\n\nfunc main() {{\n    fmt.Println("Hello from {name}!")\n}}\n',
            "go.mod": f'module {name}\n\ngo 1.21\n',
            ".gitignore": self._get_go_gitignore(),
            "internal/hello/hello.go": f'package hello\n\n// Hello function\nexport func Hello() {{\n    println("Hello from {name}!")\n}}\n',
            "internal/hello/hello_test.go": f'package hello\n\nimport "testing"\n\nfunc TestHello(t *testing.T) {{\n    Hello()\n}}\n'
        }
        
        return await self._write_project_files(path, files)
    
    async def _create_generic_project(self, name: str, path: str) -> str:
        """Create generic project structure."""
        files = {
            "README.md": f"# {name}\n\nA project created with Codestral Assistant.\n\n## Getting Started\n\n1. Configure your development environment\n2. Run the application\n3. Start coding!\n",
            ".gitignore": self._get_generic_gitignore(),
            "src/main": f'#!/usr/bin/env bash\n# Main entry point for {name}\n\necho "Hello from {name}!"\n',
            "docs/DESIGN.md": f"# Design Document for {name}\n\n## Overview\n\nThis document describes the design and architecture of the {name} project.\n\n## Getting Started\n\n[Add your getting started guide here]\n"
        }
        
        return await self._write_project_files(path, files)
    
    async def _write_project_files(self, path: str, files: Dict[str, str]) -> str:
        """Write project files to directory."""
        created_files = []
        
        for file_path, content in files.items():
            full_path = Path(path) / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            try:
                with open(full_path, 'w') as f:
                    f.write(content)
                created_files.append(file_path)
            except Exception as e:
                print(f"Warning: Could not create {file_path}: {e}")
        
        # Initialize git if not already a git repository
        try:
            git_tool = self.assistant._setup_git_tool()
            if not await git_tool.is_git_repository(path):
                await git_tool.init_repository(path)
                await git_tool.create_gitignore(Path(path).name)
        except:
            pass  # Git initialization is optional
        
        result = f"✅ Project created at {path}\n\n📁 Created files:\n"
        for file_path in created_files:
            result += f"  - {file_path}\n"
        
        result += f"\n🚀 Next steps:\n"
        result += f"  1. cd {path}\n"
        result += f"  2. codestral ask 'How should I structure this project?'\n"
        result += f"  3. Start coding!\n"
        
        return result
    
    def _get_python_gitignore(self) -> str:
        return """# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# Distribution / packaging
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
"""
    
    def _get_js_gitignore(self) -> str:
        return """# Dependencies
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Coverage
coverage/

# Environment variables
.env

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
"""
    
    def _get_rust_gitignore(self) -> str:
        return """# Cargo
target/

# Environment
.env

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
"""
    
    def _get_go_gitignore(self) -> str:
        return """# Binaries
*.exe
*.exe~
*.dll
*.so
*.dylib

# Test binary
*.test

# Output of the go coverage tool
*.out

# Dependency directories
vendor/

# Environment variables
.env

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
"""
    
    def _get_generic_gitignore(self) -> str:
        return """# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log

# Temporary files
*.tmp
*.temp
"""
    
    async def analyze_project_structure(self, path: str = ".") -> Dict[str, Any]:
        """Analyze project structure and provide insights."""
        try:
            path_obj = Path(path)
            if not path_obj.exists():
                raise Exception(f"Path {path} does not exist")
            
            structure = await self._scan_directory(path_obj)
            project_type = await self._detect_project_type(path_obj)
            recommendations = await self._get_project_recommendations(project_type, structure)
            
            return {
                'path': str(path_obj.absolute()),
                'project_type': project_type,
                'structure': structure,
                'file_count': len(structure['files']),
                'total_size': structure['total_size'],
                'recommendations': recommendations
            }
            
        except Exception as e:
            raise Exception(f"Error analyzing project structure: {e}")
    
    async def _scan_directory(self, path: Path) -> Dict[str, Any]:
        """Scan directory structure."""
        files = []
        total_size = 0
        
        for file_path in path.rglob('*'):
            if file_path.is_file():
                try:
                    stat = file_path.stat()
                    rel_path = str(file_path.relative_to(path))
                    
                    files.append({
                        'path': rel_path,
                        'size': stat.st_size,
                        'extension': file_path.suffix.lower()
                    })
                    total_size += stat.st_size
                except:
                    continue
        
        return {
            'files': sorted(files, key=lambda x: x['path']),
            'total_size': total_size,
            'directory_count': len([p for p in path.rglob('*') if p.is_dir()])
        }
    
    async def _detect_project_type(self, path: Path) -> str:
        """Detect project type based on files present."""
        # Check for specific files
        files = [f.name for f in path.glob('*') if f.is_file()]
        
        if any(f == 'Cargo.toml' for f in files):
            return 'rust'
        elif any(f == 'go.mod' for f in files):
            return 'go'
        elif any(f == 'package.json' for f in files):
            return 'javascript'
        elif any(f.endswith('.py') for f in path.rglob('*.py')):
            return 'python'
        elif any(f == 'pom.xml' for f in files):
            return 'java'
        elif any(f.endswith('.cs') for f in path.rglob('*.cs')):
            return 'csharp'
        else:
            return 'generic'
    
    async def _get_project_recommendations(self, project_type: str, structure: Dict) -> List[str]:
        """Get project recommendations based on type and structure."""
        recommendations = []
        
        if project_type == 'python':
            recommendations.extend([
                "Consider using virtual environments for dependency management",
                "Add unit tests using pytest or unittest",
                "Use type hints for better code documentation",
                "Consider using Black for code formatting"
            ])
        elif project_type == 'javascript':
            recommendations.extend([
                "Consider using ESLint for code quality",
                "Add unit tests using Jest",
                "Use a build tool like Webpack or Vite",
                "Consider using TypeScript for better type safety"
            ])
        elif project_type == 'rust':
            recommendations.extend([
                "Add unit tests using #[test]",
                "Consider using Rust formatting (rustfmt)",
                "Add documentation with cargo doc",
                "Use Clippy for linting"
            ])
        
        # General recommendations
        if structure['total_size'] > 1024 * 1024:  # 1MB
            recommendations.append("Consider organizing code into modules or packages")
        
        if len(structure['files']) > 100:
            recommendations.append("Consider splitting large projects into multiple modules")
        
        return recommendations
    
    async def suggest_project_improvements(self, path: str = ".") -> str:
        """Get AI suggestions for improving project structure."""
        try:
            analysis = await self.analyze_project_structure(path)
            
            prompt = f"""
            Analyze this project structure and provide specific recommendations for improvement:
            
            Project Type: {analysis['project_type']}
            File Count: {analysis['file_count']}
            Total Size: {analysis['total_size']:,} bytes
            
            File Structure:
            {chr(10).join([f"- {f['path']}" for f in analysis['structure']['files'][:20]])}
            {f"... and {len(analysis['structure']['files']) - 20} more files" if len(analysis['structure']['files']) > 20 else ""}
            
            Please provide:
            1. Organization improvements
            2. Best practices recommendations
            3. Missing files or structure elements
            4. Development workflow suggestions
            """
            
            messages = [
                {"role": "system", "content": "You are an expert software architect and project management consultant. Provide practical, actionable recommendations for improving project structure and development workflow."},
                {"role": "user", "content": prompt}
            ]
            
            return await self.assistant.chat(messages, temperature=0.3)
            
        except Exception as e:
            raise Exception(f"Error getting project improvement suggestions: {e}")
    
    def _setup_git_tool(self):
        """Setup git tool (placeholder - will be imported when needed)."""
        from codestral_assistanttools.git_ops import GitOperationsTool
        return GitOperationsTool(self.assistant)