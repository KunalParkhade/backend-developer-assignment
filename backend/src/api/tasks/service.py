"""
Task service layer
Business logic for task management
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from typing import Optional, List
import math

from src.db.db_models.task_models import Task, TaskStatus, TaskPriority
from src.db.db_models.user_models import User, UserRole
from src.api.tasks.schemas import TaskCreate, TaskUpdate
from src.core.errors import NotFoundException, ForbiddenException
from src.core.app_log import logger

async def create_task(db: AsyncSession, task_data: TaskCreate, user: User) -> Task:
    """
    Create a new task for the authenticated user
    """
    db_task = Task(
        title=task_data.title,
        description=task_data.description,
        status=task_data.status,
        priority=task_data.priority,
        owner_id=user.id,
        is_completed=(task_data.status == TaskStatus.DONE)
    )
    
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    
    logger.info(f"Task created: {db_task.id} by user {user.username}")
    
    return db_task

async def get_tasks(
    db: AsyncSession,
    user: User,
    skip: int = 0,
    limit: int = 10,
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    search: Optional[str] = None
) -> tuple[List[Task], int]:
    """
    Get paginated list of tasks for the authenticated user
    Admins can see all tasks, regular users only see their own
    """
    # Base query
    query = select(Task)
    count_query = select(func.count(Task.id))
    
    # Filter by owner for non-admin users
    if user.role != UserRole.ADMIN:
        query = query.where(Task.owner_id == user.id)
        count_query = count_query.where(Task.owner_id == user.id)
    
    # Apply filters
    if status:
        query = query.where(Task.status == status)
        count_query = count_query.where(Task.status == status)
    
    if priority:
        query = query.where(Task.priority == priority)
        count_query = count_query.where(Task.priority == priority)
    
    if search:
        search_filter = or_(
            Task.title.ilike(f"%{search}%"),
            Task.description.ilike(f"%{search}%")
        )
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)
    
    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination and ordering
    query = query.order_by(Task.created_at.desc()).offset(skip).limit(limit)
    
    # Execute query
    result = await db.execute(query)
    tasks = result.scalars().all()
    
    return tasks, total

async def get_task_by_id(db: AsyncSession, task_id: int, user: User) -> Task:
    """
    Get a specific task by ID
    Users can only access their own tasks, admins can access all
    """
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    
    if not task:
        raise NotFoundException(detail=f"Task with ID {task_id} not found")
    
    # Check ownership for non-admin users
    if user.role != UserRole.ADMIN and task.owner_id != user.id:
        raise ForbiddenException(detail="You don't have permission to access this task")
    
    return task

async def update_task(
    db: AsyncSession,
    task_id: int,
    task_data: TaskUpdate,
    user: User
) -> Task:
    """
    Update a task
    Users can only update their own tasks, admins can update all
    """
    task = await get_task_by_id(db, task_id, user)
    
    # Update fields if provided
    update_data = task_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(task, field, value)
    
    # Auto-update is_completed based on status
    if task_data.status == TaskStatus.DONE:
        task.is_completed = True
    elif task_data.status in [TaskStatus.TODO, TaskStatus.IN_PROGRESS]:
        task.is_completed = False
    
    await db.commit()
    await db.refresh(task)
    
    logger.info(f"Task updated: {task.id} by user {user.username}")
    
    return task

async def delete_task(db: AsyncSession, task_id: int, user: User) -> bool:
    """
    Delete a task
    Users can only delete their own tasks, admins can delete all
    """
    task = await get_task_by_id(db, task_id, user)
    
    await db.delete(task)
    await db.commit()
    
    logger.info(f"Task deleted: {task_id} by user {user.username}")
    
    return True

async def get_task_statistics(db: AsyncSession, user: User) -> dict:
    """
    Get task statistics for the user
    """
    # Base query
    if user.role == UserRole.ADMIN:
        total_query = select(func.count(Task.id))
        completed_query = select(func.count(Task.id)).where(Task.is_completed == True)
        pending_query = select(func.count(Task.id)).where(Task.is_completed == False)
    else:
        total_query = select(func.count(Task.id)).where(Task.owner_id == user.id)
        completed_query = select(func.count(Task.id)).where(
            Task.owner_id == user.id,
            Task.is_completed == True
        )
        pending_query = select(func.count(Task.id)).where(
            Task.owner_id == user.id,
            Task.is_completed == False
        )
    
    # Execute queries
    total_result = await db.execute(total_query)
    total_tasks = total_result.scalar()
    
    completed_result = await db.execute(completed_query)
    completed_tasks = completed_result.scalar()
    
    pending_result = await db.execute(pending_query)
    pending_tasks = pending_result.scalar()
    
    # Count by status
    status_counts = {}
    for status in TaskStatus:
        if user.role == UserRole.ADMIN:
            query = select(func.count(Task.id)).where(Task.status == status)
        else:
            query = select(func.count(Task.id)).where(
                Task.owner_id == user.id,
                Task.status == status
            )
        result = await db.execute(query)
        status_counts[status.value] = result.scalar()
    
    # Count by priority
    priority_counts = {}
    for priority in TaskPriority:
        if user.role == UserRole.ADMIN:
            query = select(func.count(Task.id)).where(Task.priority == priority)
        else:
            query = select(func.count(Task.id)).where(
                Task.owner_id == user.id,
                Task.priority == priority
            )
        result = await db.execute(query)
        priority_counts[priority.value] = result.scalar()
    
    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "by_status": status_counts,
        "by_priority": priority_counts
    }
