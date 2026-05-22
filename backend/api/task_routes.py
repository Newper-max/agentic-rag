from fastapi import APIRouter, HTTPException
from typing import Optional, List
from pydantic import BaseModel

router = APIRouter(prefix="/api/tasks")

class TaskCreateRequest(BaseModel):
    name: str
    description: str = ""
    task_type: str = "reminder"
    message: str
    frequency: str = "once"
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    is_enabled: bool = True
    max_runs: Optional[int] = None
    action_config: Optional[dict] = None
    notify_before: int = 0

class TaskUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    message: Optional[str] = None
    is_enabled: Optional[bool] = None
    frequency: Optional[str] = None

@router.post("/")
async def create_task(request: TaskCreateRequest):
    from services.task_manager import task_manager
    
    task = task_manager.create_task(
        name=request.name,
        description=request.description,
        task_type=request.task_type,
        message=request.message,
        frequency=request.frequency,
        start_time=request.start_time,
        end_time=request.end_time,
        is_enabled=request.is_enabled,
        max_runs=request.max_runs,
        action_config=request.action_config,
        notify_before=request.notify_before
    )
    
    return {
        "success": True,
        "task": task.to_dict()
    }

@router.get("/")
async def list_tasks(enabled_only: bool = False):
    from services.task_manager import task_manager
    
    if enabled_only:
        tasks = task_manager.get_enabled_tasks()
    else:
        tasks = task_manager.get_all_tasks()
    
    return {
        "tasks": [task.to_dict() for task in tasks],
        "total": len(tasks)
    }

@router.get("/{task_id}")
async def get_task(task_id: str):
    from services.task_manager import task_manager
    
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return task.to_dict()

@router.put("/{task_id}")
async def update_task(task_id: str, request: TaskUpdateRequest):
    from services.task_manager import task_manager
    
    task = task_manager.update_task(
        task_id,
        name=request.name,
        description=request.description,
        message=request.message,
        is_enabled=request.is_enabled,
        frequency=request.frequency
    )
    
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return {
        "success": True,
        "task": task.to_dict()
    }

@router.delete("/{task_id}")
async def delete_task(task_id: str):
    from services.task_manager import task_manager
    
    success = task_manager.delete_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return {"success": True, "message": "任务已删除"}

@router.post("/{task_id}/toggle")
async def toggle_task(task_id: str):
    from services.task_manager import task_manager
    
    task = task_manager.toggle_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return {
        "success": True,
        "task": task.to_dict(),
        "is_enabled": task.is_enabled
    }

@router.post("/{task_id}/run")
async def run_task_now(task_id: str):
    from services.task_manager import task_manager
    
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    success = await task_manager.run_task_now(task_id)
    
    return {
        "success": success,
        "message": "任务已执行" if success else "任务执行失败"
    }

@router.get("/stats/summary")
async def get_task_statistics():
    from services.task_manager import task_manager
    
    stats = task_manager.get_task_statistics()
    return stats

@router.post("/start")
async def start_scheduler():
    from services.task_manager import task_manager
    
    if task_manager.running:
        return {"success": True, "message": "调度器已在运行"}
    
    await task_manager.start()
    return {"success": True, "message": "调度器已启动"}

@router.post("/stop")
async def stop_scheduler():
    from services.task_manager import task_manager
    
    if not task_manager.running:
        return {"success": True, "message": "调度器已停止"}
    
    await task_manager.stop()
    return {"success": True, "message": "调度器已停止"}

@router.get("/status")
async def get_scheduler_status():
    from services.task_manager import task_manager
    
    return {
        "running": task_manager.running,
        "check_interval": task_manager.check_interval,
        "total_tasks": len(task_manager.get_all_tasks()),
        "enabled_tasks": len(task_manager.get_enabled_tasks())
    }
