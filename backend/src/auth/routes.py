"""
Authentication routes
Endpoints for user registration, login, token refresh, etc.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.main import get_db
from src.auth import schemas, service
from src.common.dependencies import get_current_active_user
from src.db.db_models.user_models import User

auth_router = APIRouter()

@auth_router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: schemas.UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user
    
    - **email**: Valid email address
    - **username**: Unique username (3-50 characters, alphanumeric, underscore, hyphen)
    - **password**: Strong password (min 8 chars, 1 uppercase, 1 lowercase, 1 digit)
    - **full_name**: Optional full name
    - **role**: User role (default: user)
    """
    user = await service.create_user(db, user_data)
    return user

@auth_router.post("/login", response_model=schemas.TokenResponse)
async def login(
    login_data: schemas.UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """
    Login user and receive access & refresh tokens
    
    - **username**: User's username
    - **password**: User's password
    """
    result = await service.login_user(db, login_data)
    return result

@auth_router.post("/refresh", response_model=dict)
async def refresh_token(
    token_data: schemas.RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh access token using refresh token
    
    - **refresh_token**: Valid refresh token
    """
    result = await service.refresh_access_token(db, token_data.refresh_token)
    return result

@auth_router.get("/me", response_model=schemas.UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current authenticated user information
    
    Requires: Valid access token
    """
    return current_user

@auth_router.post("/change-password", response_model=dict)
async def change_password(
    password_data: schemas.PasswordChange,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Change user password
    
    - **old_password**: Current password
    - **new_password**: New password (min 8 chars, 1 uppercase, 1 lowercase, 1 digit)
    
    Requires: Valid access token
    """
    await service.change_password(
        db,
        current_user,
        password_data.old_password,
        password_data.new_password
    )
    return {"message": "Password changed successfully"}
