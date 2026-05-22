from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from typing import Optional, List
from enum import Enum
import json
import os

class TaskStatus(Enum):
    PENDING = "pending"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"

class TaskFrequency(Enum):
    ONCE = "once"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"

@dataclass
class ScheduledTask:
    id: str
    name: str
    description: str
    task_type: str
    
    frequency: TaskFrequency = TaskFrequency.ONCE
    start_time: str
    end_time: Optional[str] = None
    
    message: str
    action_config: dict = field(default_factory=dict)
    
    status: TaskStatus = TaskStatus.PENDING
    is_enabled: bool = True
    last_run: Optional[str] = None
    next_run: Optional[str] = None
    run_count: int = 0
    max_runs: Optional[int] = None
    
    notify_before: int = 0
    repeat_interval: Optional[int] = None
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_error: Optional[str] = None
    
    def should_run(self) -> bool:
        if not self.is_enabled:
            return False
        
        if self.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
            return False
        
        if self.max_runs and self.run_count >= self.max_runs:
            self.status = TaskStatus.COMPLETED
            return False
        
        now = datetime.now()
        
        if self.next_run:
            next_run_dt = datetime.fromisoformat(self.next_run.replace('Z', '+00:00'))
            if next_run_dt <= now:
                return True
        
        return False
    
    def calculate_next_run(self) -> Optional[str]:
        if self.frequency == TaskFrequency.ONCE:
            return None
        
        current_run = datetime.now()
        
        if not self.next_run:
            current_run = datetime.fromisoformat(self.start_time.replace('Z', '+00:00'))
        
        delta_map = {
            TaskFrequency.DAILY: timedelta(days=1),
            TaskFrequency.WEEKLY: timedelta(weeks=1),
            TaskFrequency.MONTHLY: timedelta(days=30)
        }
        
        delta = delta_map.get(self.frequency, timedelta(days=1))
        next_run = current_run + delta
        
        if self.end_time:
            end_dt = datetime.fromisoformat(self.end_time.replace('Z', '+00:00'))
            if next_run > end_dt:
                self.status = TaskStatus.COMPLETED
                return None
        
        return next_run.isoformat()
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "task_type": self.task_type,
            "frequency": self.frequency.value,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "message": self.message,
            "action_config": self.action_config,
            "status": self.status.value,
            "is_enabled": self.is_enabled,
            "last_run": self.last_run,
            "next_run": self.next_run,
            "run_count": self.run_count,
            "max_runs": self.max_runs,
            "notify_before": self.notify_before,
            "repeat_interval": self.repeat_interval,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "last_error": self.last_error
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'ScheduledTask':
        data = data.copy()
        data['frequency'] = TaskFrequency(data.get('frequency', 'once'))
        data['status'] = TaskStatus(data.get('status', 'pending'))
        return ScheduledTask(**data)

class TaskStorage:
    def __init__(self, storage_path: str = None):
        self.storage_path = storage_path or os.path.join(
            os.path.dirname(__file__), "..", "data", "tasks.json"
        )
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        self.tasks: dict = {}
        self._load()
    
    def _load(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.tasks = {
                        k: ScheduledTask.from_dict(v) 
                        for k, v in data.items()
                    }
            except Exception:
                self.tasks = {}
    
    def _save(self):
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(
                    {k: v.to_dict() for k, v in self.tasks.items()},
                    f,
                    ensure_ascii=False,
                    indent=2
                )
        except Exception as e:
            print(f"Error saving tasks: {e}")
    
    def add(self, task: ScheduledTask):
        self.tasks[task.id] = task
        self._save()
    
    def get(self, task_id: str) -> Optional[ScheduledTask]:
        return self.tasks.get(task_id)
    
    def get_all(self) -> List[ScheduledTask]:
        return list(self.tasks.values())
    
    def update(self, task: ScheduledTask):
        task.updated_at = datetime.now().isoformat()
        self.tasks[task.id] = task
        self._save()
    
    def delete(self, task_id: str) -> bool:
        if task_id in self.tasks:
            del self.tasks[task_id]
            self._save()
            return True
        return False
    
    def get_pending_tasks(self) -> List[ScheduledTask]:
        return [t for t in self.tasks.values() if t.is_enabled and t.should_run()]
    
    def get_by_status(self, status: TaskStatus) -> List[ScheduledTask]:
        return [t for t in self.tasks.values() if t.status == status]
    
    def get_enabled(self) -> List[ScheduledTask]:
        return [t for t in self.tasks.values() if t.is_enabled]

task_storage = TaskStorage()
