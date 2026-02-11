from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from services.task_service import TaskService

router = APIRouter()

class TaskRequest(BaseModel):
    id: str
    duration_ms: int
    dependencies: List[str] = []

@router.post("")
def create_task(task: TaskRequest):
    try:
        TaskService.create_task(task)
        return {"message": "Task submitted"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{task_id}")
def get_task(task_id: str):
    task = TaskService.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.get("")
def list_tasks():
    return TaskService.list_tasks()
