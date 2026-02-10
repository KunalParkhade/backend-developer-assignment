"""
Authentication service layer
Business logic for user authentication
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from src.db.db_models.user_models import User, UserRole
from src.auth.schemas import UserCreate, UserLogin
from src.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from src.core.errors import ConflictException, UnauthorizedException, BadRequestException
from src.core.app_log import logger

async def create_user(db: AsyncSession, user_data: UserCreate) -> User:
    """
    Create a new user
    """
    # Check if user with email already exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise ConflictException(detail="Email already registered")
    
    # Check if username already exists
    result = await db.execute(select(User).where(User.username == user_data.username))
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise ConflictException(detail="Username already taken")
    
    # Create new user
    hashed_password = hash_password(user_data.password)
    
    db_user = User(
        email=user_data.email,
        username=user_data.username,
        full_name=user_data.full_name,
        hashed_password=hashed_password,
        role=user_data.role,
        is_active=True
    )
    
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    
    logger.info(f"New user created: {db_user.username} ({db_user.email})")
    
    return db_user

async def authenticate_user(db: AsyncSession, login_data: UserLogin) -> Optional[User]:
    """
    Authenticate user by username and password
    """
    # Find user by username
    result = await db.execute(select(User).where(User.username == login_data.username))
    user = result.scalar_one_or_none()
    
    if not user:
        logger.warning(f"Login attempt with invalid username: {login_data.username}")
        return None
    
    # Verify password
    if not verify_password(login_data.password, user.hashed_password):
        logger.warning(f"Login attempt with invalid password for user: {login_data.username}")
        return None
    
    if not user.is_active:
        logger.warning(f"Login attempt by inactive user: {login_data.username}")
        raise UnauthorizedException(detail="Account is inactive")
    
    logger.info(f"User authenticated successfully: {user.username}")
    
    return user

async def login_user(db: AsyncSession, login_data: UserLogin) -> dict:
    """
    Login user and generate tokens
    """
    user = await authenticate_user(db, login_data)
    
    if not user:
        raise UnauthorizedException(detail="Incorrect username or password")
    
    # Create tokens
    access_token = create_access_token(data={"sub": str(user.id), "role": user.role.value})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": user
    }

async def refresh_access_token(db: AsyncSession, refresh_token: str) -> dict:
    """
    Refresh access token using refresh token
    """
    try:
        payload = decode_token(refresh_token)
        
        if payload.get("type") != "refresh":
            raise UnauthorizedException(detail="Invalid token type")
        
        user_id = payload.get("sub")
        if not user_id:
            raise UnauthorizedException(detail="Invalid token")
        
        # Get user
        result = await db.execute(select(User).where(User.id == int(user_id)))
        user = result.scalar_one_or_none()
        
        if not user or not user.is_active:
            raise UnauthorizedException(detail="User not found or inactive")
        
        # Create new access token
        access_token = create_access_token(data={"sub": str(user.id), "role": user.role.value})
        
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
    
    except Exception as e:
        logger.error(f"Token refresh error: {str(e)}")
        raise UnauthorizedException(detail="Could not refresh token")

async def change_password(db: AsyncSession, user: User, old_password: str, new_password: str) -> bool:
    """
    Change user password
    """
    # Verify old password
    if not verify_password(old_password, user.hashed_password):
        raise BadRequestException(detail="Incorrect current password")
    
    # Update password
    user.hashed_password = hash_password(new_password)
    await db.commit()
    
    logger.info(f"Password changed for user: {user.username}")
    
    return True
