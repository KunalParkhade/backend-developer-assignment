"""
Database initialization script
Creates initial tables and optionally seeds data
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.db.main import create_tables, drop_tables, AsyncSessionLocal
from src.db.db_models.user_models import User, UserRole
from src.db.db_models.task_models import Task  # Import Task to resolve relationship
from src.core.security import hash_password
from src.core.app_log import logger

async def init_db():
    """Initialize database with tables"""
    logger.info("Creating database tables...")
    await create_tables()
    logger.info("Database tables created successfully!")

async def seed_data():
    """Seed initial data"""
    logger.info("Seeding initial data...")
    
    async with AsyncSessionLocal() as session:
        try:
            # Create admin user
            admin = User(
                email="admin@example.com",
                username="admin",
                full_name="Admin User",
                hashed_password=hash_password("Admin123"),
                role=UserRole.ADMIN,
                is_active=True
            )
            session.add(admin)
            
            # Create test user
            test_user = User(
                email="user@example.com",
                username="testuser",
                full_name="Test User",
                hashed_password=hash_password("User123"),
                role=UserRole.USER,
                is_active=True
            )
            session.add(test_user)
            
            await session.commit()
            logger.info("Initial data seeded successfully!")
            logger.info("Admin user: admin / Admin123")
            logger.info("Test user: testuser / User123")
            
        except Exception as e:
            await session.rollback()
            logger.error(f"Error seeding data: {str(e)}")
            raise

async def reset_db():
    """Drop and recreate all tables"""
    logger.warning("Dropping all tables...")
    await drop_tables()
    await init_db()

async def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Database management script")
    parser.add_argument(
        "command",
        choices=["init", "seed", "reset"],
        help="Command to run: init (create tables), seed (add initial data), reset (drop and recreate)"
    )
    
    args = parser.parse_args()
    
    if args.command == "init":
        await init_db()
    elif args.command == "seed":
        await seed_data()
    elif args.command == "reset":
        await reset_db()
        await seed_data()

if __name__ == "__main__":
    asyncio.run(main())
