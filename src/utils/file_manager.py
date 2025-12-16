"""
File utilities for the No-Code Agent System
"""

import os
import json
import yaml
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
import mimetypes


class FileManager:
    """Manages file operations for the agent system"""
    
    def __init__(self, base_dir: str = "data"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)
    
    def save_json(self, data: Dict[str, Any], filepath: Union[str, Path]) -> Path:
        """Save data as JSON file"""
        file_path = self._ensure_path(filepath)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return file_path
    
    def load_json(self, filepath: Union[str, Path]) -> Optional[Dict[str, Any]]:
        """Load data from JSON file"""
        file_path = self._ensure_path(filepath)
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return None
    
    def save_yaml(self, data: Dict[str, Any], filepath: Union[str, Path]) -> Path:
        """Save data as YAML file"""
        file_path = self._ensure_path(filepath)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
        
        return file_path
    
    def load_yaml(self, filepath: Union[str, Path]) -> Optional[Dict[str, Any]]:
        """Load data from YAML file"""
        file_path = self._ensure_path(filepath)
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except yaml.YAMLError:
            return None
    
    def save_text(self, content: str, filepath: Union[str, Path]) -> Path:
        """Save text content to file"""
        file_path = self._ensure_path(filepath)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return file_path
    
    def load_text(self, filepath: Union[str, Path]) -> Optional[str]:
        """Load text content from file"""
        file_path = self._ensure_path(filepath)
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return None
    
    def copy_file(self, src: Union[str, Path], dst: Union[str, Path]) -> Path:
        """Copy a file"""
        src_path = self._ensure_path(src)
        dst_path = self._ensure_path(dst)
        
        # Ensure destination directory exists
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.copy2(src_path, dst_path)
        return dst_path
    
    def move_file(self, src: Union[str, Path], dst: Union[str, Path]) -> Path:
        """Move a file"""
        src_path = self._ensure_path(src)
        dst_path = self._ensure_path(dst)
        
        # Ensure destination directory exists
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.move(str(src_path), str(dst_path))
        return dst_path
    
    def delete_file(self, filepath: Union[str, Path]) -> bool:
        """Delete a file"""
        file_path = self._ensure_path(filepath)
        
        try:
            if file_path.exists():
                file_path.unlink()
                return True
        except OSError:
            pass
        
        return False
    
    def create_directory(self, path: Union[str, Path]) -> Path:
        """Create a directory"""
        dir_path = self._ensure_path(path)
        dir_path.mkdir(parents=True, exist_ok=True)
        return dir_path
    
    def list_files(self, directory: Union[str, Path], pattern: str = "*") -> List[Path]:
        """List files in directory matching pattern"""
        dir_path = self._ensure_path(directory)
        
        if not dir_path.exists() or not dir_path.is_dir():
            return []
        
        return list(dir_path.glob(pattern))
    
    def get_file_info(self, filepath: Union[str, Path]) -> Optional[Dict[str, Any]]:
        """Get file information"""
        file_path = self._ensure_path(filepath)
        
        if not file_path.exists():
            return None
        
        stat = file_path.stat()
        
        return {
            'name': file_path.name,
            'path': str(file_path),
            'size': stat.st_size,
            'modified': stat.st_mtime,
            'is_file': file_path.is_file(),
            'is_dir': file_path.is_dir(),
            'mime_type': mimetypes.guess_type(str(file_path))[0]
        }
    
    def backup_file(self, filepath: Union[str, Path], backup_dir: str = "backups") -> Optional[Path]:
        """Create a backup of a file"""
        file_path = self._ensure_path(filepath)
        
        if not file_path.exists():
            return None
        
        # Create backup directory
        backup_path = self._ensure_path(f"{backup_dir}/{file_path.name}")
        
        # Create timestamped backup
        import time
        timestamp = int(time.time())
        backup_file = backup_path.parent / f"{file_path.stem}_{timestamp}{file_path.suffix}"
        
        # Ensure backup directory exists
        backup_file.parent.mkdir(parents=True, exist_ok=True)
        
        return self.copy_file(file_path, backup_file)
    
    def _ensure_path(self, path: Union[str, Path]) -> Path:
        """Ensure path is absolute and within base directory"""
        if isinstance(path, str):
            path = Path(path)
        
        # If path is relative, make it relative to base_dir
        if not path.is_absolute():
            path = self.base_dir / path
        
        return path.resolve()
    
    def cleanup_temp_files(self, max_age_hours: int = 24):
        """Clean up temporary files older than specified age"""
        import time
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        temp_dir = self.base_dir / "temp"
        if not temp_dir.exists():
            return
        
        cleaned_files = []
        for file_path in temp_dir.rglob("*"):
            if file_path.is_file():
                file_age = current_time - file_path.stat().st_mtime
                if file_age > max_age_seconds:
                    try:
                        file_path.unlink()
                        cleaned_files.append(str(file_path))
                    except OSError:
                        pass
        
        return cleaned_files