from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

# Request/Response Schemas

class SchoolCreate(BaseModel):
    name: str
    email: EmailStr
    location: str
    phone: str
    website: Optional[str] = None

class SchoolUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    location: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None

class SchoolResponse(BaseModel):
    id: str
    name: str
    email: str
    location: str
    phone: str
    website: Optional[str] = None
    created_at: datetime

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: Optional[str] = None  # For creating new users with password
    role: str  # admin, responsible, teacher, student
    school_id: Optional[str] = None
    specialization: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    address: Optional[str] = None
    course_ids: Optional[List[str]] = None  # For assigning courses to students

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    specialization: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    address: Optional[str] = None
    course_ids: Optional[List[str]] = None  # For assigning courses to students

class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    school_id: Optional[str] = None
    created_at: datetime

class MajorCreate(BaseModel):
    school_id: Optional[str] = None
    name: str
    description: Optional[str] = None
    code: str
    department: Optional[str] = None

class MajorUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    code: Optional[str] = None
    department: Optional[str] = None

class MajorResponse(BaseModel):
    id: str
    school_id: Optional[str] = None
    name: str
    description: Optional[str] = None
    code: str
    department: Optional[str] = None
    created_at: datetime

class YearCreate(BaseModel):
    major_id: str
    name: str
    description: Optional[str] = None
    level_order: int

class YearUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    level_order: Optional[int] = None

class YearResponse(BaseModel):
    id: str
    major_id: str
    name: str
    description: Optional[str] = None
    level_order: int
    created_at: datetime

class CourseCreate(BaseModel):
    year_id: str
    name: str
    description: Optional[str] = None
    credits: Optional[int] = None
    teacher_ids: List[str] = Field(default_factory=list)

class CourseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    credits: Optional[int] = None
    teacher_ids: Optional[List[str]] = None

class CourseResponse(BaseModel):
    id: str
    year_id: str
    name: str
    description: Optional[str] = None
    credits: Optional[int] = None
    teacher_ids: List[str] = Field(default_factory=list)
    created_at: datetime

class MaterialCreate(BaseModel):
    course_id: str
    teacher_id: str
    title: str
    description: Optional[str] = None
    file_url: str
    file_name: Optional[str] = None
    material_type: str  # exam, mock_exam, lab, resource, exercise

class MaterialUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    file_url: Optional[str] = None
    file_name: Optional[str] = None
    material_type: Optional[str] = None

class MaterialResponse(BaseModel):
    id: str
    course_id: str
    teacher_id: str
    title: str
    description: Optional[str] = None
    file_url: str
    file_name: Optional[str] = None
    material_type: str
    created_at: datetime

class LoginRequest(BaseModel):
    email: EmailStr

class LoginResponse(BaseModel):
    status: str
    user: UserResponse
    role: str
