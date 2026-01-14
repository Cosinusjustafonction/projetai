# 🎓 School Management System

A full-stack school management application with complete CRUD operations, built with **FastAPI** (backend) and **Next.js** (frontend).

## ✨ Features

### Backend (FastAPI)
- ✅ Complete RESTful API with full CRUD operations
- ✅ MongoDB database integration
- ✅ Pydantic schemas for data validation
- ✅ CORS enabled for frontend integration
- ✅ Comprehensive error handling
- ✅ Async/await for better performance

### Frontend (Next.js + React)
- ✅ Modern UI with Tailwind CSS
- ✅ Role-based dashboards (Admin, Responsible, Teacher, Student)
- ✅ Real-time data synchronization
- ✅ Centralized API client
- ✅ Responsive design
- ✅ TypeScript support

### Data Models
- 🏫 **Schools** - Educational institutions
- 👥 **Users** - Admin, Responsible, Teachers, Students
- 🎓 **Majors** - Academic programs
- 📅 **Years/Levels** - Academic year levels
- 📚 **Courses** - Individual courses
- 📄 **Materials** - Course resources (PDFs, labs, exams)
- 🎯 **Learning Paths** - Personalized student learning journeys

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- MongoDB (local or MongoDB Atlas)

### Backend Setup

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure environment variables:**
Create a `.env` file:
```env
MONGO_DETAILS=mongodb://localhost:27017
```

3. **Seed the database:**
```bash
python seed_data.py
```

4. **Start the backend server:**
```bash
python -m uvicorn main:app --reload
```

Backend will run at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start the development server:**
```bash
npm run dev
```

Frontend will run at: `http://localhost:3000`

## 📚 API Documentation

### Base URL
```
http://localhost:8000/api
```

### Key Endpoints

#### Authentication
- `POST /api/login` - Login with email

#### Schools
- `GET /api/schools` - List all schools
- `POST /api/schools` - Create school
- `GET /api/schools/{id}` - Get school by ID
- `PUT /api/schools/{id}` - Update school
- `DELETE /api/schools/{id}` - Delete school

#### Users
- `GET /api/users` - List all users
- `GET /api/users/role/{role}` - List users by role
- `POST /api/users` - Create user
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user

#### Majors
- `GET /api/majors` - List all majors
- `POST /api/majors` - Create major
- `PUT /api/majors/{id}` - Update major
- `DELETE /api/majors/{id}` - Delete major

#### Years/Levels
- `GET /api/years` - List all years
- `POST /api/years` - Create year
- `PUT /api/years/{id}` - Update year
- `DELETE /api/years/{id}` - Delete year

#### Courses
- `GET /api/courses` - List all courses
- `POST /api/courses` - Create course
- `PUT /api/courses/{id}` - Update course
- `DELETE /api/courses/{id}` - Delete course

#### Materials
- `GET /api/materials` - List all materials
- `GET /api/materials/course/{course_id}` - Get materials by course
- `POST /api/materials` - Create material
- `PUT /api/materials/{id}` - Update material
- `DELETE /api/materials/{id}` - Delete material

#### Learning Paths
- `GET /api/learning-paths/student/{student_id}` - Get student paths
- `POST /api/learning-paths/generate` - Generate new path
- `PUT /api/learning-paths/{id}/progress` - Update progress

📖 **Full API Documentation:** See [API_DOCUMENTATION.md](./API_DOCUMENTATION.md)

## 🧪 Testing

Run the comprehensive test suite:
```bash
python test_api.py
```

This will test all CRUD operations across all endpoints.

## 🗂️ Project Structure

```
aiserious/
├── main.py                 # FastAPI application entry point
├── schemas.py              # Pydantic request/response schemas
├── seed_data.py           # Database seeding script
├── test_api.py            # API testing script
├── school_management/     # Django-style project structure
│   ├── database.py        # MongoDB connection
│   └── settings.py        # Configuration
├── schools/               # Main app module
│   ├── models.py          # Pydantic models
│   ├── routes.py          # API routes
│   └── serializers.py     # Data serializers
└── frontend/              # Next.js frontend
    ├── app/               # App directory (Next.js 13+)
    │   ├── admin/         # Admin dashboard
    │   ├── responsible/   # Responsible dashboard
    │   ├── teacher/       # Teacher dashboard
    │   ├── learn/         # Student learning path
    │   └── ...
    ├── components/        # React components
    └── lib/
        └── api.ts         # API client

```

## 👤 Default Users (After Seeding)

```
Admin:
  Email: admin@mta.ma
  Password: admin

Responsible:
  Email: resp@mta.ma
  Password: resp

Teacher:
  Email: teacher@mta.ma
  Password: teacher

Student:
  Email: student@mta.ma
  Password: student
```

## 🔧 Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **MongoDB** - NoSQL database
- **Motor** - Async MongoDB driver
- **Pydantic** - Data validation
- **python-dotenv** - Environment management

### Frontend
- **Next.js 14** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Lucide React** - Icons

## 📝 Development Notes

### Adding New Endpoints

1. **Define schema in `schemas.py`:**
```python
class NewItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
```

2. **Add route in `schools/routes.py`:**
```python
@router.post("/items", response_model=ItemResponse)
async def create_item(item: NewItemCreate):
    # Implementation
    pass
```

3. **Add to frontend API client:**
```typescript
// frontend/lib/api.ts
export const API = {
  // ... existing methods
  createItem: (data: any) => apiRequest("/items", "POST", data),
};
```

### Database Helpers

The `serialize_doc()` helper in `routes.py` converts MongoDB documents to JSON-serializable format:
```python
def serialize_doc(doc) -> dict:
    if doc:
        doc["id"] = str(doc["_id"])
        del doc["_id"]
        return doc
    return None
```

## 🐛 Troubleshooting

### Backend won't start
- Check MongoDB is running
- Verify `.env` file exists with correct `MONGO_DETAILS`
- Check port 8000 is not in use

### Frontend won't start
- Run `npm install` in frontend directory
- Check port 3000 is not in use
- Verify backend is running first

### CORS errors
- Ensure backend CORS middleware includes frontend URL
- Check `origins` list in `main.py`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

Built with modern best practices for educational management systems.

---

**Happy Coding! 🚀**
