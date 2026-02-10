# Database Schema Documentation

## Overview

The database uses PostgreSQL with SQLAlchemy async ORM. The schema follows these principles:

- **Timestamps**: All tables have `created_at` and `updated_at` timestamps
- **Soft Deletes**: Foreign key cascades handle deletions
- **Indexing**: Strategic indexes for performance
- **Constraints**: Enforced data integrity

---

## Tables

### 1. Users Table

Stores user account information and authentication details.

**Table Name:** `users`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO INCREMENT | Unique user identifier |
| email | VARCHAR(255) | UNIQUE, NOT NULL | User's email address |
| username | VARCHAR(100) | UNIQUE, NOT NULL | User's unique username |
| hashed_password | VARCHAR(255) | NOT NULL | Bcrypt hashed password |
| full_name | VARCHAR(255) | NULLABLE | User's full name |
| is_active | BOOLEAN | DEFAULT TRUE | Account active status |
| role | ENUM | DEFAULT 'user' | User role (user/admin) |
| created_at | TIMESTAMP | NOT NULL | Account creation timestamp |
| updated_at | TIMESTAMP | NOT NULL | Last update timestamp |

**Indexes:**
- Primary key index on `id`
- Unique index on `email`
- Unique index on `username`

**Relationships:**
- One-to-Many with `tasks` (user can have multiple tasks)

**SQL Schema:**
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    role VARCHAR(20) DEFAULT 'user' NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);

-- Role check constraint
ALTER TABLE users ADD CONSTRAINT check_user_role 
    CHECK (role IN ('user', 'admin'));
```

---

### 2. Tasks Table

Stores task information created by users.

**Table Name:** `tasks`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO INCREMENT | Unique task identifier |
| title | VARCHAR(255) | NOT NULL | Task title |
| description | TEXT | NULLABLE | Task description |
| status | ENUM | DEFAULT 'todo' | Task status |
| priority | ENUM | DEFAULT 'medium' | Task priority |
| is_completed | BOOLEAN | DEFAULT FALSE | Completion flag |
| owner_id | INTEGER | FOREIGN KEY, NOT NULL | Reference to user |
| created_at | TIMESTAMP | NOT NULL | Task creation timestamp |
| updated_at | TIMESTAMP | NOT NULL | Last update timestamp |

**Indexes:**
- Primary key index on `id`
- Index on `owner_id` (foreign key)
- Composite index on `owner_id, status` for filtering
- Index on `created_at` for sorting

**Relationships:**
- Many-to-One with `users` (task belongs to one user)

**Foreign Keys:**
- `owner_id` references `users(id)` with CASCADE delete

**SQL Schema:**
```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'todo' NOT NULL,
    priority VARCHAR(20) DEFAULT 'medium' NOT NULL,
    is_completed BOOLEAN DEFAULT FALSE NOT NULL,
    owner_id INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    
    -- Foreign key
    CONSTRAINT fk_tasks_owner 
        FOREIGN KEY (owner_id) 
        REFERENCES users(id) 
        ON DELETE CASCADE
);

-- Indexes
CREATE INDEX idx_tasks_owner_id ON tasks(owner_id);
CREATE INDEX idx_tasks_owner_status ON tasks(owner_id, status);
CREATE INDEX idx_tasks_created_at ON tasks(created_at DESC);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_priority ON tasks(priority);

-- Check constraints
ALTER TABLE tasks ADD CONSTRAINT check_task_status 
    CHECK (status IN ('todo', 'in_progress', 'done'));

ALTER TABLE tasks ADD CONSTRAINT check_task_priority 
    CHECK (priority IN ('low', 'medium', 'high'));
```

---

## Enumerations

### UserRole Enum
```python
class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"
```

### TaskStatus Enum
```python
class TaskStatus(str, enum.Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
```

### TaskPriority Enum
```python
class TaskPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
```

---

## Entity Relationship Diagram

```
┌─────────────────────┐
│      Users          │
├─────────────────────┤
│ id (PK)             │
│ email (UNIQUE)      │
│ username (UNIQUE)   │
│ hashed_password     │
│ full_name           │
│ is_active           │
│ role                │
│ created_at          │
│ updated_at          │
└──────────┬──────────┘
           │
           │ 1:N
           │
┌──────────▼──────────┐
│      Tasks          │
├─────────────────────┤
│ id (PK)             │
│ title               │
│ description         │
│ status              │
│ priority            │
│ is_completed        │
│ owner_id (FK)       │
│ created_at          │
│ updated_at          │
└─────────────────────┘
```

---

## Database Functions

### Automatic Timestamp Updates

```sql
-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for users table
CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for tasks table
CREATE TRIGGER update_tasks_updated_at 
    BEFORE UPDATE ON tasks
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

---

## Sample Queries

### Get all tasks for a user with filters
```sql
SELECT * FROM tasks
WHERE owner_id = 1
  AND status = 'todo'
  AND priority = 'high'
ORDER BY created_at DESC
LIMIT 10 OFFSET 0;
```

### Get task statistics for a user
```sql
SELECT 
    COUNT(*) as total_tasks,
    SUM(CASE WHEN is_completed = TRUE THEN 1 ELSE 0 END) as completed_tasks,
    SUM(CASE WHEN is_completed = FALSE THEN 1 ELSE 0 END) as pending_tasks
FROM tasks
WHERE owner_id = 1;
```

### Get tasks by status count
```sql
SELECT 
    status,
    COUNT(*) as count
FROM tasks
WHERE owner_id = 1
GROUP BY status;
```

---

## Data Migration

### Initial Setup
```bash
# Run database initialization script
python scripts/init_db.py reset
```

This creates:
- All tables with proper schema
- Default admin user (admin / Admin123)
- Default test user (testuser / User123)

### Future Migrations (with Alembic)

```bash
# Generate migration
alembic revision --autogenerate -m "Add new column"

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

---

## Performance Optimization

### 1. Indexes
- Composite index on `(owner_id, status)` for filtered queries
- Index on `created_at` for sorting
- Indexes on foreign keys

### 2. Connection Pooling
```python
# SQLAlchemy configuration
pool_size=10
max_overflow=20
pool_pre_ping=True
```

### 3. Query Optimization
- Use pagination to limit result sets
- Select only needed columns
- Use async queries for non-blocking I/O

### 4. Future Optimizations
- Implement read replicas for scaling reads
- Add database sharding for horizontal scaling
- Use materialized views for complex aggregations
- Implement query result caching

---

## Backup and Recovery

### Backup
```bash
# Create database backup
docker-compose exec db pg_dump -U postgres taskmanager > backup.sql

# Create compressed backup
docker-compose exec db pg_dump -U postgres taskmanager | gzip > backup.sql.gz
```

### Restore
```bash
# Restore from backup
docker-compose exec -T db psql -U postgres taskmanager < backup.sql

# Restore from compressed backup
gunzip < backup.sql.gz | docker-compose exec -T db psql -U postgres taskmanager
```

---

## Security Considerations

1. **Password Storage**: Bcrypt hashing with salt
2. **SQL Injection**: Prevented by SQLAlchemy ORM
3. **Cascade Deletes**: User deletion removes all associated tasks
4. **Data Validation**: Enforced at application and database level
5. **Encryption**: Use SSL for database connections in production

---

## Monitoring

### Useful Queries for Monitoring

**Active users count:**
```sql
SELECT COUNT(*) FROM users WHERE is_active = TRUE;
```

**Tasks created today:**
```sql
SELECT COUNT(*) FROM tasks 
WHERE created_at >= CURRENT_DATE;
```

**Most active users:**
```sql
SELECT 
    u.username,
    COUNT(t.id) as task_count
FROM users u
LEFT JOIN tasks t ON u.id = t.owner_id
GROUP BY u.id, u.username
ORDER BY task_count DESC
LIMIT 10;
```

**Database size:**
```sql
SELECT pg_size_pretty(pg_database_size('taskmanager'));
```
