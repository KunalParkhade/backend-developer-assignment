# Task Management API - Full Stack Application

A scalable REST API with authentication, role-based access control, and a React frontend for task management.

## 🚀 Features

### Backend
- ✅ **User Authentication**: JWT-based authentication with access and refresh tokens
- ✅ **Role-Based Access Control**: User and Admin roles with different permissions
- ✅ **Password Security**: Bcrypt hashing with strong password validation
- ✅ **Task Management**: Full CRUD operations for tasks
- ✅ **API Versioning**: `/api/v1` prefix for future compatibility
- ✅ **Comprehensive Validation**: Request/response validation with Pydantic
- ✅ **Error Handling**: Global exception handlers with proper HTTP status codes
- ✅ **Database**: PostgreSQL with SQLAlchemy async ORM
- ✅ **Logging**: Structured logging for debugging and monitoring
- ✅ **API Documentation**: Auto-generated Swagger/ReDoc documentation
- ✅ **Scalable Architecture**: Layered architecture following DDD principles

### Frontend
- ✅ **React 18**: Modern React with hooks
- ✅ **Authentication UI**: Login and registration pages
- ✅ **Protected Routes**: JWT-based route protection
- ✅ **Task Dashboard**: View, create, edit, and delete tasks
- ✅ **Filtering & Search**: Filter tasks by status, priority, and search
- ✅ **Statistics**: Real-time task statistics and metrics
- ✅ **Responsive Design**: Mobile-friendly UI
- ✅ **Toast Notifications**: User feedback for all operations
- ✅ **Token Refresh**: Automatic token refresh on expiry

## 📁 Project Structure

```
backend-developer-assignment/
├── backend/
│   ├── src/
│   │   ├── core/           # Core configurations, security, errors
│   │   ├── db/             # Database setup and models
│   │   ├── auth/           # Authentication module
│   │   ├── api/            # API modules (tasks)
│   │   ├── common/         # Shared utilities and dependencies
│   │   ├── main.py         # FastAPI application
│   │   └── middleware.py   # Middleware registration
│   ├── scripts/            # Utility scripts
│   ├── requirements.txt    # Python dependencies
│   ├── Dockerfile          # Docker configuration
│   └── .env.example        # Environment variables template
│
├── frontend/
│   ├── src/
│   │   ├── pages/          # React pages (Login, Register, Dashboard)
│   │   ├── components/     # Reusable components
│   │   ├── api.js          # API client with interceptors
│   │   ├── AuthContext.js  # Authentication context
│   │   └── App.js          # Main application component
│   ├── public/             # Static assets
│   ├── package.json        # Node dependencies
│   └── Dockerfile          # Docker configuration
│
├── docker-compose.yml      # Docker Compose configuration
├── README.md              # This file
└── docs/                  # Additional documentation
```

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI 0.109+
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0 (async)
- **Authentication**: JWT (python-jose)
- **Password Hashing**: Bcrypt (passlib)
- **Validation**: Pydantic 2.0
- **Server**: Uvicorn (ASGI)

### Frontend
- **Framework**: React 18
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Notifications**: React Toastify
- **Styling**: Custom CSS

### DevOps
- **Containerization**: Docker & Docker Compose
- **Database**: PostgreSQL (containerized)

## 🚦 Getting Started

### Prerequisites
- Docker & Docker Compose
- Git

### Quick Start with Docker (Recommended)

1. **Clone the repository**
```bash
git clone https://github.com/KunalParkhade/backend-developer-assignment.git
cd backend-developer-assignment
```

2. **Set up environment variables**
```bash
# Backend
cp backend/.env.example backend/.env

# Frontend
cp frontend/.env.example frontend/.env
```

3. **Start all services**
```bash
docker-compose up -d
```

4. **Initialize the database**
```bash
docker-compose exec backend python scripts/init_db.py reset
```

This will:
- Start PostgreSQL database
- Start FastAPI backend on http://localhost:8000
- Start React frontend on http://localhost:3000
- Create database tables and seed initial data

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation (Swagger)**: http://localhost:8000/api/v1/docs
- **API Documentation (ReDoc)**: http://localhost:8000/api/v1/redoc

### Test Accounts

After initializing the database, you can use these test accounts:

**Admin Account:**
- Username: `admin`
- Password: `Admin123`

**User Account:**
- Username: `testuser`
- Password: `User123`

## 📖 Manual Setup (Without Docker)

### Backend Setup

1. **Create virtual environment**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up PostgreSQL**
```bash
# Install PostgreSQL and create database
createdb taskmanager
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

5. **Initialize database**
```bash
python scripts/init_db.py reset
```

6. **Run the server**
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. **Install dependencies**
```bash
cd frontend
npm install
```

2. **Configure environment**
```bash
cp .env.example .env
```

3. **Start development server**
```bash
npm start
```

## 🔐 Authentication Flow

1. **Registration**: User registers with email, username, and password
2. **Password Validation**: Strong password requirements enforced
3. **Password Hashing**: Bcrypt with salt
4. **Login**: Returns access token (30min) and refresh token (7 days)
5. **Token Storage**: Tokens stored in localStorage
6. **Protected Routes**: JWT verified on each request
7. **Token Refresh**: Automatic refresh when access token expires
8. **Logout**: Clears tokens from localStorage

## 🎯 API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /register` - Register new user
- `POST /login` - Login user
- `POST /refresh` - Refresh access token
- `GET /me` - Get current user info
- `POST /change-password` - Change password

### Tasks (`/api/v1/tasks`)
- `GET /` - Get paginated tasks (with filters)
- `POST /` - Create new task
- `GET /{id}` - Get specific task
- `PUT /{id}` - Update task
- `DELETE /{id}` - Delete task
- `GET /statistics` - Get task statistics

For detailed API documentation, visit http://localhost:8000/api/v1/docs

## 👥 Role-Based Access Control

### User Role
- Can create, read, update, and delete **only their own tasks**
- Can view their own statistics
- Cannot access other users' tasks

### Admin Role
- Can view **all tasks** from all users
- Can view system-wide statistics
- Can update and delete any task
- Has full system access

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    role VARCHAR(50) DEFAULT 'user',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Tasks Table
```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(50) DEFAULT 'todo',
    priority VARCHAR(50) DEFAULT 'medium',
    is_completed BOOLEAN DEFAULT FALSE,
    owner_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

## 📊 Scalability & Best Practices

### Current Implementation
- ✅ **Layered Architecture**: Separation of routes, services, and models
- ✅ **Dependency Injection**: FastAPI's DI for database sessions
- ✅ **Async Operations**: Non-blocking database queries
- ✅ **Connection Pooling**: SQLAlchemy connection pool
- ✅ **Pagination**: Efficient data retrieval
- ✅ **Indexing**: Database indexes on foreign keys and unique fields
- ✅ **Error Handling**: Comprehensive error handling
- ✅ **Logging**: Application and request logging
- ✅ **Environment Configuration**: Pydantic settings management

### Future Scalability Options

For detailed scalability strategies, see [SCALABILITY.md](docs/SCALABILITY.md)

#### 1. **Caching Layer** - Redis for caching user sessions and statistics
#### 2. **Microservices** - Separate auth, task, and notification services
#### 3. **Message Queue** - Celery for background tasks
#### 4. **Database Optimization** - Read replicas and sharding
#### 5. **Load Balancing** - Multiple backend instances with Nginx
#### 6. **Monitoring** - Prometheus, Grafana, Sentry
#### 7. **API Rate Limiting** - Prevent abuse
#### 8. **CDN** - For frontend static assets

## 🔒 Security Features

- ✅ **Password Hashing**: Bcrypt with salt
- ✅ **JWT Tokens**: Short-lived access tokens, long-lived refresh tokens
- ✅ **Password Validation**: Complexity requirements
- ✅ **Input Sanitization**: Pydantic validation
- ✅ **SQL Injection Prevention**: SQLAlchemy ORM
- ✅ **CORS Configuration**: Configurable allowed origins
- ✅ **HTTPS Ready**: SSL/TLS support
- ✅ **Role-Based Authorization**: User/Admin separation

## 📚 Documentation

- [API Documentation](docs/API_DOCUMENTATION.md) - Detailed API reference
- [Database Schema](docs/DATABASE_SCHEMA.md) - Database design and queries
- [Scalability Notes](docs/SCALABILITY.md) - Architecture and scaling strategies

## 🐛 Troubleshooting

### Database Connection Issues
```bash
docker-compose ps                 # Check if PostgreSQL is running
docker-compose logs db            # View database logs
docker-compose restart db         # Restart database
```

### Backend Not Starting
```bash
docker-compose logs backend       # Check backend logs
docker-compose up --build backend # Rebuild container
```

### Frontend Not Loading
```bash
docker-compose logs frontend      # Check frontend logs
docker-compose up --build frontend # Rebuild container
```

## 📄 License

This project is created for educational purposes.

## 👨‍💻 Author

**Kunal Parkhade**
- GitHub: [@KunalParkhade](https://github.com/KunalParkhade)

## 🙏 Acknowledgments

- FastAPI documentation and community
- React documentation
- SQLAlchemy documentation