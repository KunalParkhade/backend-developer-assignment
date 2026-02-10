# API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

All protected endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer <access_token>
```

---

## Authentication Endpoints

### 1. Register User

**Endpoint:** `POST /auth/register`

**Description:** Register a new user account

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "johndoe",
  "password": "SecurePass123",
  "full_name": "John Doe"
}
```

**Password Requirements:**
- Minimum 8 characters
- At least 1 uppercase letter
- At least 1 lowercase letter
- At least 1 digit

**Response:** `201 Created`
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "is_active": true,
  "role": "user",
  "created_at": "2026-02-10T10:00:00Z"
}
```

**Error Responses:**
- `409 Conflict` - Email or username already exists
- `422 Unprocessable Entity` - Validation error

---

### 2. Login

**Endpoint:** `POST /auth/login`

**Description:** Login and receive JWT tokens

**Request Body:**
```json
{
  "username": "johndoe",
  "password": "SecurePass123"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "johndoe",
    "full_name": "John Doe",
    "is_active": true,
    "role": "user",
    "created_at": "2026-02-10T10:00:00Z"
  }
}
```

**Token Validity:**
- Access Token: 30 minutes
- Refresh Token: 7 days

**Error Responses:**
- `401 Unauthorized` - Invalid credentials
- `403 Forbidden` - Account inactive

---

### 3. Refresh Token

**Endpoint:** `POST /auth/refresh`

**Description:** Get a new access token using refresh token

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

### 4. Get Current User

**Endpoint:** `GET /auth/me`

**Description:** Get authenticated user's information

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "is_active": true,
  "role": "user",
  "created_at": "2026-02-10T10:00:00Z"
}
```

---

### 5. Change Password

**Endpoint:** `POST /auth/change-password`

**Description:** Change user password

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "old_password": "SecurePass123",
  "new_password": "NewSecurePass456"
}
```

**Response:** `200 OK`
```json
{
  "message": "Password changed successfully"
}
```

---

## Task Endpoints

### 1. Create Task

**Endpoint:** `POST /tasks/`

**Description:** Create a new task

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "title": "Complete project documentation",
  "description": "Write comprehensive API documentation",
  "status": "todo",
  "priority": "high"
}
```

**Field Options:**
- `status`: "todo", "in_progress", "done"
- `priority`: "low", "medium", "high"

**Response:** `201 Created`
```json
{
  "id": 1,
  "title": "Complete project documentation",
  "description": "Write comprehensive API documentation",
  "status": "todo",
  "priority": "high",
  "is_completed": false,
  "owner_id": 1,
  "created_at": "2026-02-10T10:00:00Z",
  "updated_at": "2026-02-10T10:00:00Z"
}
```

---

### 2. Get Tasks (Paginated)

**Endpoint:** `GET /tasks/`

**Description:** Get paginated list of tasks with optional filters

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int, default: 1) - Page number
- `page_size` (int, default: 10, max: 100) - Items per page
- `status` (string, optional) - Filter by status
- `priority` (string, optional) - Filter by priority
- `search` (string, optional) - Search in title and description

**Example Request:**
```
GET /tasks/?page=1&page_size=10&status=todo&priority=high&search=documentation
```

**Response:** `200 OK`
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Complete project documentation",
      "description": "Write comprehensive API documentation",
      "status": "todo",
      "priority": "high",
      "is_completed": false,
      "owner_id": 1,
      "created_at": "2026-02-10T10:00:00Z",
      "updated_at": "2026-02-10T10:00:00Z"
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 10,
  "total_pages": 1
}
```

---

### 3. Get Task by ID

**Endpoint:** `GET /tasks/{task_id}`

**Description:** Get a specific task

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "title": "Complete project documentation",
  "description": "Write comprehensive API documentation",
  "status": "todo",
  "priority": "high",
  "is_completed": false,
  "owner_id": 1,
  "created_at": "2026-02-10T10:00:00Z",
  "updated_at": "2026-02-10T10:00:00Z"
}
```

**Error Responses:**
- `404 Not Found` - Task not found
- `403 Forbidden` - Not authorized to access this task

---

### 4. Update Task

**Endpoint:** `PUT /tasks/{task_id}`

**Description:** Update a task (partial update supported)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:** (all fields optional)
```json
{
  "title": "Updated title",
  "description": "Updated description",
  "status": "in_progress",
  "priority": "medium"
}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "title": "Updated title",
  "description": "Updated description",
  "status": "in_progress",
  "priority": "medium",
  "is_completed": false,
  "owner_id": 1,
  "created_at": "2026-02-10T10:00:00Z",
  "updated_at": "2026-02-10T10:30:00Z"
}
```

---

### 5. Delete Task

**Endpoint:** `DELETE /tasks/{task_id}`

**Description:** Delete a task

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `200 OK`
```json
{
  "message": "Task deleted successfully"
}
```

---

### 6. Get Task Statistics

**Endpoint:** `GET /tasks/statistics`

**Description:** Get task statistics for the current user (admins see all)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response:** `200 OK`
```json
{
  "total_tasks": 10,
  "completed_tasks": 3,
  "pending_tasks": 7,
  "by_status": {
    "todo": 5,
    "in_progress": 2,
    "done": 3
  },
  "by_priority": {
    "low": 2,
    "medium": 5,
    "high": 3
  }
}
```

---

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error message",
  "error": true
}
```

### HTTP Status Codes

- `200 OK` - Request successful
- `201 Created` - Resource created
- `400 Bad Request` - Invalid request
- `401 Unauthorized` - Authentication required or failed
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `409 Conflict` - Resource conflict (e.g., duplicate)
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Server error

---

## Postman Collection

Import this collection to test all endpoints:

1. Create a new Postman collection
2. Set collection variable `base_url` to `http://localhost:8000/api/v1`
3. Set collection variable `access_token` after login
4. Use `{{base_url}}` and `{{access_token}}` in requests

### Example Postman Requests:

**Login:**
```
POST {{base_url}}/auth/login
Body: {
  "username": "admin",
  "password": "Admin123"
}
```

**Create Task:**
```
POST {{base_url}}/tasks/
Headers: Authorization: Bearer {{access_token}}
Body: {
  "title": "Test Task",
  "priority": "high"
}
```

---

## Rate Limiting (Future Implementation)

Recommended rate limits:
- Authentication endpoints: 5 requests/minute/IP
- API endpoints: 100 requests/minute/user
- Public endpoints: 20 requests/minute/IP

---

## Versioning

Current API version: `v1`

All endpoints are prefixed with `/api/v1`

Future versions will use `/api/v2`, etc.
