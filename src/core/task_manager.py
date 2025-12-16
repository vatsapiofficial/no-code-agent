"""
Task Manager - Handles task lifecycle and persistence
"""

import json
import asyncio
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging


class TaskManager:
    """Manages task lifecycle, persistence, and monitoring"""
    
    def __init__(self, settings):
        self.settings = settings
        self.logger = logging.getLogger(__name__)
        self.data_dir = Path(settings.get('storage.data_dir', 'data'))
        self.temp_dir = Path(settings.get('storage.temp_dir', 'temp'))
        
        # Create directories
        self.data_dir.mkdir(exist_ok=True)
        self.temp_dir.mkdir(exist_ok=True)
        
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        self.task_queue: List[Dict[str, Any]] = []
    
    async def create_task(self, task_data: Dict[str, Any]) -> str:
        """Create a new task"""
        task_id = self._generate_task_id()
        
        task = {
            'id': task_id,
            'title': task_data.get('title', 'Untitled Task'),
            'description': task_data.get('description', ''),
            'priority': task_data.get('priority', 'medium'),
            'status': 'pending',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'context': task_data.get('context', {}),
            'metadata': task_data.get('metadata', {})
        }
        
        self.active_tasks[task_id] = task
        await self._save_task(task)
        
        self.logger.info(f"Created task {task_id}: {task['title']}")
        return task_id
    
    async def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task by ID"""
        # Check active tasks first
        if task_id in self.active_tasks:
            return self.active_tasks[task_id]
        
        # Try to load from storage
        task_file = self.data_dir / f"task_{task_id}.json"
        if task_file.exists():
            with open(task_file, 'r') as f:
                task = json.load(f)
                self.active_tasks[task_id] = task
                return task
        
        return None
    
    async def update_task(self, task_id: str, updates: Dict[str, Any]) -> bool:
        """Update task with new data"""
        task = await self.get_task(task_id)
        if not task:
            return False
        
        # Update fields
        for key, value in updates.items():
            task[key] = value
        
        task['updated_at'] = datetime.now().isoformat()
        self.active_tasks[task_id] = task
        
        # Save to storage
        await self._save_task(task)
        
        self.logger.info(f"Updated task {task_id}")
        return True
    
    async def delete_task(self, task_id: str) -> bool:
        """Delete a task"""
        if task_id in self.active_tasks:
            del self.active_tasks[task_id]
        
        # Remove from storage
        task_file = self.data_dir / f"task_{task_id}.json"
        if task_file.exists():
            task_file.unlink()
        
        self.logger.info(f"Deleted task {task_id}")
        return True
    
    async def list_tasks(self, status: str = None, limit: int = None) -> List[Dict[str, Any]]:
        """List all tasks, optionally filtered by status"""
        tasks = list(self.active_tasks.values())
        
        if status:
            tasks = [task for task in tasks if task.get('status') == status]
        
        # Sort by creation date (newest first)
        tasks.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        
        if limit:
            tasks = tasks[:limit]
        
        return tasks
    
    async def add_to_queue(self, task_id: str, priority: str = 'normal'):
        """Add task to execution queue"""
        task = await self.get_task(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        queue_item = {
            'task_id': task_id,
            'priority': priority,
            'queued_at': datetime.now().isoformat()
        }
        
        # Insert based on priority
        if priority == 'high':
            self.task_queue.insert(0, queue_item)
        elif priority == 'low':
            self.task_queue.append(queue_item)
        else:
            # Find position for normal priority
            insert_pos = 0
            for i, item in enumerate(self.task_queue):
                if item['priority'] == 'high':
                    insert_pos = i + 1
                elif item['priority'] == 'normal':
                    insert_pos = i + 1
            self.task_queue.insert(insert_pos, queue_item)
        
        self.logger.info(f"Added task {task_id} to queue with {priority} priority")
    
    async def get_next_task(self) -> Optional[Dict[str, Any]]:
        """Get the next task from the queue"""
        if not self.task_queue:
            return None
        
        queue_item = self.task_queue.pop(0)
        task = await self.get_task(queue_item['task_id'])
        
        if task:
            self.logger.info(f"Retrieved next task from queue: {task['id']}")
            return task
        
        return None
    
    async def get_queue_status(self) -> Dict[str, Any]:
        """Get the current status of the task queue"""
        priority_counts = {'high': 0, 'normal': 0, 'low': 0}
        
        for item in self.task_queue:
            priority = item['priority']
            priority_counts[priority] += 1
        
        return {
            'total_queued': len(self.task_queue),
            'priority_breakdown': priority_counts,
            'queue': self.task_queue.copy()
        }
    
    async def _save_task(self, task: Dict[str, Any]):
        """Save task to storage"""
        if not self.settings.get('storage.backup_enabled', True):
            return
        
        task_file = self.data_dir / f"task_{task['id']}.json"
        with open(task_file, 'w') as f:
            json.dump(task, f, indent=2)
    
    def _generate_task_id(self) -> str:
        """Generate a unique task ID"""
        import uuid
        return str(uuid.uuid4())[:12]
    
    async def cleanup_old_tasks(self, days: int = 30):
        """Clean up old completed/failed tasks"""
        cutoff_date = datetime.now().timestamp() - (days * 24 * 60 * 60)
        
        tasks_to_remove = []
        for task_id, task in self.active_tasks.items():
            updated_at = datetime.fromisoformat(task['updated_at']).timestamp()
            if updated_at < cutoff_date and task.get('status') in ['completed', 'failed']:
                tasks_to_remove.append(task_id)
        
        for task_id in tasks_to_remove:
            await self.delete_task(task_id)
        
        self.logger.info(f"Cleaned up {len(tasks_to_remove)} old tasks")