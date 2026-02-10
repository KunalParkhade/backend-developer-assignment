"""
Task Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from src.db.db_models.task_models import TaskStatus, TaskPriority

class TaskBase(BaseModel):
    """Base task schema"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[TaskStatus] = TaskStatus.TODO
    priority: Optional[TaskPriority] = TaskPriority.MEDIUM

class TaskCreate(TaskBase):
    """Task creation schema"""
    pass

class TaskUpdate(BaseModel):
    """Task update schema - all fields optional"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    is_completed: Optional[bool] = None

class TaskResponse(TaskBase):
    """Task response schema"""
    id: int
    is_completed: bool
    owner_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class TaskListResponse(BaseModel):
    """Paginated task list response"""
    tasks: list[TaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
