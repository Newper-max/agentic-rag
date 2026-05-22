import asyncio
from typing import Dict, List, Optional
from datetime import datetime
import uuid
from models.scheduled_task import ScheduledTask, TaskStatus, TaskFrequency, task_storage

class TaskManager:
    def __init__(self):
        self.tasks = task_storage
        self.running = False
        self.check_interval = 60
        self._scheduler_task = None
        self._notification_callbacks = []
    
    def register_notification_callback(self, callback):
        self._notification_callbacks.append(callback)
    
    async def start(self):
        self.running = True
        self._scheduler_task = asyncio.create_task(self._scheduler_loop())
    
    async def stop(self):
        self.running = False
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass
    
    async def _scheduler_loop(self):
        while self.running:
            try:
                await self._check_and_run_tasks()
            except Exception as e:
                print(f"Task scheduler error: {e}")
            
            await asyncio.sleep(self.check_interval)
    
    async def _check_and_run_tasks(self):
        pending_tasks = self.tasks.get_pending_tasks()
        
        for task in pending_tasks:
            try:
                await self._execute_task(task)
            except Exception as e:
                task.status = TaskStatus.FAILED
                task.last_error = str(e)
                self.tasks.update(task)
    
    async def _execute_task(self, task: ScheduledTask):
        try:
            task.last_run = datetime.now().isoformat()
            task.run_count += 1
            
            if task.task_type == "reminder":
                await self._send_reminder(task)
            elif task.task_type == "action":
                await self._execute_action(task)
            elif task.task_type == "report":
                await self._generate_report(task)
            
            task.next_run = task.calculate_next_run()
            
            if not task.next_run and task.frequency == TaskFrequency.ONCE:
                task.status = TaskStatus.COMPLETED
            
            self.tasks.update(task)
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.last_error = str(e)
            self.tasks.update(task)
            raise
    
    async def _send_reminder(self, task: ScheduledTask):
        notification = {
            "type": "reminder",
            "title": task.name,
            "message": task.message,
            "task_id": task.id,
            "time": task.next_run,
            "task_type": task.task_type
        }
        
        for callback in self._notification_callbacks:
            try:
                await callback(notification)
            except Exception as e:
                print(f"Notification callback error: {e}")
        
        return notification
    
    async def _execute_action(self, task: ScheduledTask):
        action_config = task.action_config
        
        if action_config.get("action_type") == "api_call":
            await self._execute_api_action(action_config)
        elif action_config.get("action_type") == "query":
            await self._execute_query_action(action_config)
        
        return {"executed": True, "task_id": task.id}
    
    async def _execute_api_action(self, config: dict):
        import requests
        
        url = config.get("url")
        method = config.get("method", "GET")
        headers = config.get("headers", {})
        body = config.get("body", {})
        
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=body)
        elif method == "PUT":
            response = requests.put(url, headers=headers, json=body)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        return response.json()
    
    async def _execute_query_action(self, config: dict):
        query = config.get("query")
        if query:
            return {"query": query, "executed": True}
        return {"executed": False, "reason": "No query provided"}
    
    async def _generate_report(self, task: ScheduledTask):
        report_config = task.action_config
        
        if report_config.get("report_type") == "usage":
            from services.usage_tracker import usage_tracker
            stats = usage_tracker.get_statistics()
            return {"report": stats, "task_id": task.id}
        
        return {"generated": True, "task_id": task.id}
    
    def create_task(
        self,
        name: str,
        description: str,
        task_type: str,
        message: str,
        frequency: str = "once",
        start_time: str = None,
        end_time: str = None,
        is_enabled: bool = True,
        max_runs: int = None,
        action_config: dict = None,
        notify_before: int = 0
    ) -> ScheduledTask:
        task_id = str(uuid.uuid4())
        
        if start_time is None:
            start_time = datetime.now().isoformat()
        
        task = ScheduledTask(
            id=task_id,
            name=name,
            description=description,
            task_type=task_type,
            message=message,
            frequency=TaskFrequency(frequency),
            start_time=start_time,
            end_time=end_time,
            is_enabled=is_enabled,
            max_runs=max_runs,
            action_config=action_config or {},
            notify_before=notify_before,
            next_run=start_time,
            status=TaskStatus.ACTIVE if is_enabled else TaskStatus.PAUSED
        )
        
        self.tasks.add(task)
        return task
    
    def get_task(self, task_id: str) -> Optional[ScheduledTask]:
        return self.tasks.get(task_id)
    
    def get_all_tasks(self) -> List[ScheduledTask]:
        return self.tasks.get_all()
    
    def get_enabled_tasks(self) -> List[ScheduledTask]:
        return self.tasks.get_enabled()
    
    def update_task(
        self,
        task_id: str,
        name: str = None,
        description: str = None,
        message: str = None,
        is_enabled: bool = None,
        frequency: str = None
    ) -> Optional[ScheduledTask]:
        task = self.tasks.get(task_id)
        if not task:
            return None
        
        if name is not None:
            task.name = name
        if description is not None:
            task.description = description
        if message is not None:
            task.message = message
        if is_enabled is not None:
            task.is_enabled = is_enabled
            if is_enabled:
                task.status = TaskStatus.ACTIVE
            else:
                task.status = TaskStatus.PAUSED
        if frequency is not None:
            task.frequency = TaskFrequency(frequency)
            task.next_run = task.calculate_next_run()
        
        self.tasks.update(task)
        return task
    
    def delete_task(self, task_id: str) -> bool:
        return self.tasks.delete(task_id)
    
    def toggle_task(self, task_id: str) -> Optional[ScheduledTask]:
        task = self.tasks.get(task_id)
        if not task:
            return None
        
        task.is_enabled = not task.is_enabled
        task.status = TaskStatus.ACTIVE if task.is_enabled else TaskStatus.PAUSED
        
        if task.is_enabled and not task.next_run:
            task.next_run = task.calculate_next_run()
        
        self.tasks.update(task)
        return task
    
    async def run_task_now(self, task_id: str) -> bool:
        task = self.tasks.get(task_id)
        if not task:
            return False
        
        try:
            await self._execute_task(task)
            return True
        except Exception as e:
            print(f"Task execution error: {e}")
            return False
    
    def get_task_statistics(self) -> Dict:
        all_tasks = self.tasks.get_all()
        
        return {
            "total": len(all_tasks),
            "active": len([t for t in all_tasks if t.is_enabled]),
            "paused": len([t for t in all_tasks if t.status == TaskStatus.PAUSED]),
            "completed": len([t for t in all_tasks if t.status == TaskStatus.COMPLETED]),
            "failed": len([t for t in all_tasks if t.status == TaskStatus.FAILED]),
            "by_type": {
                "reminder": len([t for t in all_tasks if t.task_type == "reminder"]),
                "action": len([t for t in all_tasks if t.task_type == "action"]),
                "report": len([t for t in all_tasks if t.task_type == "report"])
            }
        }

task_manager = TaskManager()
