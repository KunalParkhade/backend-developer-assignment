"""
Task routes
CRUD endpoints for task management
"""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import math

from src.db.main import get_db
from src.api.tasks import schemas, service
from src.common.dependencies import get_current_active_user
from src.db.db_models.user_models import User
from src.db.db_models.task_models import TaskStatus, TaskPriority
from src.core.config import settings

tasks_router = APIRouter()

@tasks_router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: schemas.TaskCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new task
    
    - **title**: Task title (required, 1-255 characters)
    - **description**: Task description (optional)
    - **status**: Task status (todo, in_progress, done) - default: todo
    - **priority**: Task priority (low, medium, high) - default: medium
    
    Requires: Valid access token
    """
    task = await service.create_task(db, task_data, current_user)
    return task

@tasks_router.get("/", response_model=schemas.TaskListResponse)
async def get_tasks(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated list of tasks
    
    - Users see only their own tasks
    - Admins see all tasks
    
    Query parameters:
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 10, max: 100)
    - **status**: Filter by status (todo, in_progress, done)
    - **priority**: Filter by priority (low, medium, high)
    - **search**: Search in title and description
    
    Requires: Valid access token
    """
    skip = (page - 1) * page_size
    tasks, total = await service.get_tasks(
        db,
        current_user,
        skip=skip,
        limit=page_size,
        status=status,
        priority=priority,
        search=search
    )
    
    total_pages = math.ceil(total / page_size) if total > 0 else 0
    
    return {
        "tasks": tasks,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }

@tasks_router.get("/statistics", response_model=dict)
async def get_task_statistics(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get task statistics
    
    Returns counts of tasks by status and priority
    
    Requires: Valid access token
    """
    stats = await service.get_task_statistics(db, current_user)
    return stats

@tasks_router.get("/{task_id}", response_model=schemas.TaskResponse)
async def get_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific task by ID
    
    - Users can only access their own tasks
    - Admins can access all tasks
    
    Requires: Valid access token
    """
    task = await service.get_task_by_id(db, task_id, current_user)
    return task

@tasks_router.put("/{task_id}", response_model=schemas.TaskResponse)
async def update_task(
    task_id: int,
    task_data: schemas.TaskUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a task
    
    - Users can only update their own tasks
    - Admins can update all tasks
    
    All fields are optional - only provided fields will be updated
    
    Requires: Valid access token
    """
    task = await service.update_task(db, task_id, task_data, current_user)
    return task

@tasks_router.delete("/{task_id}", status_code=status.HTTP_200_OK)
async def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a task
    
    - Users can only delete their own tasks
    - Admins can delete all tasks
    
    Requires: Valid access token
    """
    await service.delete_task(db, task_id, current_user)
    return {"message": "Task deleted successfully"}
