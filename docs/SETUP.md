# Setup Instructions

## Prerequisites

Make sure you have the following installed:
- Docker Desktop (includes Docker Compose)
- Git
- (Optional) Node.js 18+ and Python 3.11+ for local development

## Step-by-Step Setup Guide

### 1. Clone the Repository

```bash
git clone https://github.com/KunalParkhade/backend-developer-assignment.git
cd backend-developer-assignment
```

### 2. Configure Environment Variables

**Backend Configuration:**
```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` if needed (default values work for Docker setup):
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT secret key (change in production!)
- `ALLOWED_ORIGINS`: CORS origins for frontend

**Frontend Configuration:**
```bash
cd ../frontend
cp .env.example .env
```

The default `REACT_APP_API_URL=http://localhost:8000/api/v1` works for Docker setup.

### 3. Start the Application

From the root directory:

```bash
cd ..
docker-compose up -d
```

This command will:
- Pull required Docker images
- Build backend and frontend containers
- Start PostgreSQL database
- Start all services

**Wait for services to start** (about 30-60 seconds)

Check if all services are running:
```bash
docker-compose ps
```

You should see three services running:
- `taskmanager_db` (PostgreSQL)
- `taskmanager_backend` (FastAPI)
- `taskmanager_frontend` (React)

### 4. Initialize the Database

```bash
docker-compose exec backend python scripts/init_db.py reset
```

This will:
- Create database tables (users, tasks)
- Seed initial test data
- Create admin and test user accounts

### 5. Verify Installation

**Backend Health Check:**
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy", "version": "1.0.0"}
```

**Access Services:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs (Swagger): http://localhost:8000/api/v1/docs
- API Docs (ReDoc): http://localhost:8000/api/v1/redoc

### 6. Login and Test

Open http://localhost:3000 in your browser.

**Test Accounts:**

**Admin Account:**
- Username: `admin`
- Password: `Admin123`

**Regular User:**
- Username: `testuser`
- Password: `User123`

---

## Local Development Setup (Without Docker)

If you prefer to run services locally without Docker:

### Backend Setup

1. **Install PostgreSQL**
```bash
# macOS
brew install postgresql@15
brew services start postgresql@15

# Ubuntu/Debian
sudo apt-get install postgresql-15
sudo systemctl start postgresql
```

2. **Create Database**
```bash
createdb taskmanager
```

3. **Setup Python Environment**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

4. **Configure Environment**
```bash
cp .env.example .env
```

Edit `.env` and update `DATABASE_URL`:
```
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/taskmanager
```

5. **Initialize Database**
```bash
python scripts/init_db.py reset
```

6. **Run Backend**
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. **Install Node.js Dependencies**
```bash
cd frontend
npm install
```

2. **Configure Environment**
```bash
cp .env.example .env
```

3. **Run Frontend**
```bash
npm start
```

The app will open at http://localhost:3000

---

## Testing with Postman

### Import Collection

1. Open Postman
2. Click "Import"
3. Select `docs/Task_Management_API.postman_collection.json`
4. The collection will be imported with all endpoints

### Set Collection Variables

1. In Postman, go to the collection
2. Click on "Variables" tab
3. Set `base_url` to `http://localhost:8000/api/v1`
4. Save

### Test Authentication Flow

1. Run "Login User" or "Login as Test User" request
   - This will automatically save access and refresh tokens
2. Run "Get Current User" to verify authentication
3. Try any protected endpoint

---

## Common Issues and Solutions

### Port Already in Use

**Error:** Port 8000, 3000, or 5432 already in use

**Solution:**
```bash
# Find process using port
lsof -i :8000  # or :3000 or :5432

# Kill process
kill -9 <PID>

# Or change ports in docker-compose.yml
```

### Database Connection Failed

**Error:** Could not connect to database

**Solution:**
```bash
# Check if database is running
docker-compose ps

# View database logs
docker-compose logs db

# Restart database
docker-compose restart db

# If still failing, recreate containers
docker-compose down
docker-compose up -d
```

### Backend Not Starting

**Error:** Backend container exits immediately

**Solution:**
```bash
# View backend logs
docker-compose logs backend

# Common issues:
# 1. Database not ready - wait a few more seconds
# 2. Environment variables not set - check .env file
# 3. Port conflict - change port in docker-compose.yml

# Rebuild backend
docker-compose up --build backend
```

### Frontend Not Loading

**Error:** Frontend shows blank page or errors

**Solution:**
```bash
# View frontend logs
docker-compose logs frontend

# Check if backend is accessible
curl http://localhost:8000/health

# Rebuild frontend
docker-compose up --build frontend

# Check browser console for errors
```

### Cannot Access API Documentation

**Problem:** http://localhost:8000/api/v1/docs not loading

**Solution:**
```bash
# Check if backend is running
docker-compose ps

# Access root endpoint
curl http://localhost:8000/

# Check logs for errors
docker-compose logs backend
```

---

## Stopping the Application

### Stop Services but Keep Data
```bash
docker-compose stop
```

### Stop and Remove Containers (Keep Data)
```bash
docker-compose down
```

### Stop and Remove Everything (Including Data)
```bash
docker-compose down -v
```

---

## Updating the Application

### Pull Latest Changes
```bash
git pull origin main
```

### Rebuild and Restart
```bash
docker-compose down
docker-compose up --build -d
```

### Re-initialize Database (if schema changed)
```bash
docker-compose exec backend python scripts/init_db.py reset
```

---

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/api/v1/docs
2. **Test with Frontend**: Create, update, and delete tasks
3. **Check Documentation**: Review files in `docs/` folder
4. **Try Different Users**: Login as admin and regular user
5. **Test Role-Based Access**: See permission differences

---

## Support

If you encounter issues:
1. Check the logs: `docker-compose logs <service>`
2. Review documentation in `docs/` folder
3. Check GitHub issues
4. Contact: [GitHub](https://github.com/KunalParkhade)
