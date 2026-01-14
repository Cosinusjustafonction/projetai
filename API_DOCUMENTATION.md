# School Management System - API Documentation

## Overview
This document provides complete API documentation for the School Management System with full CRUD operations.

## Base URL
```
http://localhost:8000/api
```

## Authentication
Currently using simple email-based login. In production, implement JWT tokens.

---

## API Endpoints

### 🔐 Authentication

#### Login
```http
POST /api/login
```
**Request Body:**
```json
{
  "email": "user@example.com"
}
```
**Response:**
```json
{
  "status": "ok",
  "user": {
    "id": "...",
    "name": "User Name",
    "email": "user@example.com",
    "role": "student"
  },
  "role": "student"
}
```

---

### 🏫 Schools

#### List All Schools
```http
GET /api/schools
```

#### Get Single School
```http
GET /api/schools/{id}
```

#### Create School
```http
POST /api/schools
```
**Request Body:**
```json
{
  "name": "Tech University",
  "email": "info@tech.edu",
  "location": "City, State",
  "phone": "+1-555-0100",
  "website": "https://tech.edu"
}
```

#### Update School
```http
PUT /api/schools/{id}
```
**Request Body:** (all fields optional)
```json
{
  "name": "Updated Name",
  "location": "New Location"
}
```

#### Delete School
```http
DELETE /api/schools/{id}
```

---

### 👥 Users

#### List All Users
```http
GET /api/users
```

#### List Users by Role
```http
GET /api/users/role/{role}
```
**Roles:** `admin`, `responsible`, `teacher`, `student`

#### Get Single User
```http
GET /api/users/{id}
```

#### Create User
```http
POST /api/users
```
**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "role": "teacher",
  "school_id": "school_id_here",
  "specialization": "Computer Science",
  "phone": "+1-555-0200"
}
```

#### Update User
```http
PUT /api/users/{id}
```

#### Delete User
```http
DELETE /api/users/{id}
```

---

### 🎓 Majors

#### List All Majors
```http
GET /api/majors
```

#### Get Single Major
```http
GET /api/majors/{id}
```

#### Create Major
```http
POST /api/majors
```
**Request Body:**
```json
{
  "school_id": "school_id_here",
  "name": "Computer Science",
  "code": "CS",
  "description": "Bachelor of Science in Computer Science",
  "department": "Engineering"
}
```

#### Update Major
```http
PUT /api/majors/{id}
```

#### Delete Major
```http
DELETE /api/majors/{id}
```

---

### 📅 Years/Levels

#### List All Years
```http
GET /api/years
```

#### Get Single Year
```http
GET /api/years/{id}
```

#### Create Year
```http
POST /api/years
```
**Request Body:**
```json
{
  "major_id": "major_id_here",
  "name": "First Year",
  "description": "Foundation courses",
  "level_order": 1
}
```

#### Update Year
```http
PUT /api/years/{id}
```

#### Delete Year
```http
DELETE /api/years/{id}
```

---

### 📚 Courses

#### List All Courses
```http
GET /api/courses
```

#### Get Single Course
```http
GET /api/courses/{id}
```

#### Create Course
```http
POST /api/courses
```
**Request Body:**
```json
{
  "year_id": "year_id_here",
  "name": "Introduction to Programming",
  "description": "Learn Python fundamentals",
  "credits": 4,
  "teacher_ids": ["teacher_id_1", "teacher_id_2"]
}
```

#### Update Course
```http
PUT /api/courses/{id}
```

#### Delete Course
```http
DELETE /api/courses/{id}
```

---

### 📄 Materials

#### List All Materials
```http
GET /api/materials
```

#### Get Materials by Course
```http
GET /api/materials/course/{course_id}
```

#### Get Single Material
```http
GET /api/materials/{id}
```

#### Create Material
```http
POST /api/materials
```
**Request Body:**
```json
{
  "course_id": "course_id_here",
  "teacher_id": "teacher_id_here",
  "title": "Lecture 1: Introduction",
  "description": "Course introduction slides",
  "file_url": "https://example.com/lecture1.pdf",
  "material_type": "resource"
}
```
**Material Types:** `resource`, `lab`, `exercise`, `exam`, `mock_exam`

#### Update Material
```http
PUT /api/materials/{id}
```

#### Delete Material
```http
DELETE /api/materials/{id}
```

---

### 🎯 Learning Paths

#### Get Student Learning Paths
```http
GET /api/learning-paths/student/{student_id}
```

#### Generate Learning Path
```http
POST /api/learning-paths/generate
```
**Request Body:**
```json
{
  "student_id": "student_id_here",
  "course_id": "course_id_here",
  "resource_ids": ["resource_id_1", "resource_id_2"]
}
```

#### Update Learning Path Progress
```http
PUT /api/learning-paths/{id}/progress
```
**Request Body:**
```json
{
  "node_id": "node_1",
  "is_completed": true
}
```

---

## Error Responses

All endpoints return consistent error responses:

```json
{
  "detail": "Error message here"
}
```

**Common Status Codes:**
- `200` - Success
- `400` - Bad Request (invalid data)
- `401` - Unauthorized
- `404` - Not Found
- `500` - Internal Server Error

---

## Frontend Integration

The frontend uses a centralized API client in `/frontend/lib/api.ts`:

```typescript
import { API } from '@/lib/api';

// Example usage
const schools = await API.getSchools();
const school = await API.createSchool(data);
await API.deleteSchool(id);
```

---

## Testing

### Using cURL

```bash
# Login
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@mta.ma"}'

# Get all schools
curl http://localhost:8000/api/schools

# Create a course
curl -X POST http://localhost:8000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "year_id": "...",
    "name": "Advanced AI",
    "credits": 4,
    "teacher_ids": []
  }'
```

### Using Python requests

```python
import requests

BASE_URL = "http://localhost:8000/api"

# Login
response = requests.post(f"{BASE_URL}/login", json={"email": "admin@mta.ma"})
print(response.json())

# Get schools
response = requests.get(f"{BASE_URL}/schools")
schools = response.json()
print(schools)
```

---

## Database Schema

### Collections
- `schools` - School information
- `users` - All users (admin, responsible, teacher, student)
- `majors` - Academic programs
- `years` - Academic levels within majors
- `courses` - Individual courses
- `materials` - Course materials and resources
- `learning_paths` - Student learning paths

### Relationships
```
School → Majors → Years → Courses → Materials
                            ↓
                        Teachers (many-to-many)
                            ↓
                        Students (enrolled)
```

---

## Running the Application

### Backend
```bash
cd /path/to/aiserious
python -m uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Seed Database
```bash
python seed_data.py
```

---

## Next Steps

1. ✅ Implement JWT authentication
2. ✅ Add file upload for materials
3. ✅ Implement real-time notifications
4. ✅ Add search and filtering
5. ✅ Implement role-based permissions
6. ✅ Add pagination for large datasets
7. ✅ Implement caching
8. ✅ Add comprehensive testing
