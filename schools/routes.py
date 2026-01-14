from fastapi import APIRouter, Body, HTTPException, status, UploadFile, File, Form, BackgroundTasks
from fastapi.encoders import jsonable_encoder
from typing import List, Optional
from bson import ObjectId
from datetime import datetime
import os
import uuid
from pathlib import Path

from school_management.database import (
    school_collection,
    user_collection,
    course_collection,
    material_collection,
    learning_path_collection,
    major_collection,
    year_collection,
)
from schemas import (
    SchoolCreate, SchoolUpdate, SchoolResponse,
    UserCreate, UserUpdate, UserResponse,
    MajorCreate, MajorUpdate, MajorResponse,
    YearCreate, YearUpdate, YearResponse,
    CourseCreate, CourseUpdate, CourseResponse,
    MaterialCreate, MaterialUpdate, MaterialResponse,
    LoginRequest, LoginResponse
)

# Import PDF ingestion for RAG
try:
    from tools.pdf_ingestion import PDFIngestionTool
    PDF_INGESTION_AVAILABLE = True
except ImportError:
    PDF_INGESTION_AVAILABLE = False

router = APIRouter()

# Helper functions
def serialize_doc(doc) -> dict:
    """Convert MongoDB document to dict with string ID"""
    if not doc:
        return None
    
    # Create a copy to avoid modifying the original
    result = {}
    for key, value in doc.items():
        if key == "_id":
            result["id"] = str(value)
        elif isinstance(value, ObjectId):
            result[key] = str(value)
        elif isinstance(value, list):
            result[key] = [str(item) if isinstance(item, ObjectId) else item for item in value]
        else:
            result[key] = value
    return result

def validate_object_id(id: str) -> ObjectId:
    """Validate and convert string to ObjectId"""
    try:
        return ObjectId(id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ID format")

# --- Auth / Login ---
@router.post("/login", response_description="Login user")
async def login(data: LoginRequest):
    user = await user_collection.find_one({"email": data.email})
    if user:
        user_data = serialize_doc(user)
        return {
            "status": "ok",
            "user": user_data,
            "role": user_data.get("role", "student")
        }
    raise HTTPException(status_code=401, detail="Invalid credentials")

# --- Schools CRUD ---
@router.get("/schools", response_description="List all schools", response_model=List[SchoolResponse])
async def list_schools():
    schools = []
    async for school in school_collection.find():
        schools.append(serialize_doc(school))
    return schools

@router.get("/schools/{id}", response_description="Get single school", response_model=SchoolResponse)
async def get_school(id: str):
    school = await school_collection.find_one({"_id": validate_object_id(id)})
    if school:
        return serialize_doc(school)
    raise HTTPException(status_code=404, detail="School not found")

@router.post("/schools", response_description="Add new school", response_model=SchoolResponse)
async def create_school(school: SchoolCreate):
    school_data = school.model_dump()
    school_data["created_at"] = datetime.now()
    new_school = await school_collection.insert_one(school_data)
    created_school = await school_collection.find_one({"_id": new_school.inserted_id})
    return serialize_doc(created_school)

@router.put("/schools/{id}", response_description="Update school", response_model=SchoolResponse)
async def update_school(id: str, school: SchoolUpdate):
    update_data = {k: v for k, v in school.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    result = await school_collection.update_one(
        {"_id": validate_object_id(id)},
        {"$set": update_data}
    )
    if result.modified_count == 0:
        existing = await school_collection.find_one({"_id": validate_object_id(id)})
        if not existing:
            raise HTTPException(status_code=404, detail="School not found")
    
    updated_school = await school_collection.find_one({"_id": validate_object_id(id)})
    return serialize_doc(updated_school)

@router.delete("/schools/{id}", response_description="Delete school")
async def delete_school(id: str):
    result = await school_collection.delete_one({"_id": validate_object_id(id)})
    if result.deleted_count == 1:
        return {"status": "ok", "message": "School deleted successfully"}
    raise HTTPException(status_code=404, detail="School not found")

# --- Users CRUD ---
@router.get("/users", response_description="List all users", response_model=List[UserResponse])
async def list_users():
    users = []
    async for user in user_collection.find():
        users.append(serialize_doc(user))
    return users

@router.get("/users/role/{role}", response_description="List users by role", response_model=List[UserResponse])
async def list_users_by_role(role: str):
    users = []
    async for user in user_collection.find({"role": role}):
        users.append(serialize_doc(user))
    return users

@router.get("/users/{id}", response_description="Get single user", response_model=UserResponse)
async def get_user(id: str):
    user = await user_collection.find_one({"_id": validate_object_id(id)})
    if user:
        return serialize_doc(user)
    raise HTTPException(status_code=404, detail="User not found")

@router.post("/users", response_description="Create new user", response_model=UserResponse)
async def create_user(user: UserCreate):
    # Check if email already exists
    existing = await user_collection.find_one({"email": user.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_data = user.model_dump()
    user_data["created_at"] = datetime.now()
    # Convert school_id string to ObjectId if present
    if "school_id" in user_data and user_data["school_id"]:
        user_data["school_id"] = validate_object_id(user_data["school_id"])
    new_user = await user_collection.insert_one(user_data)
    created_user = await user_collection.find_one({"_id": new_user.inserted_id})
    return serialize_doc(created_user)

@router.put("/users/{id}", response_description="Update user", response_model=UserResponse)
async def update_user(id: str, user: UserUpdate):
    update_data = {k: v for k, v in user.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    result = await user_collection.update_one(
        {"_id": validate_object_id(id)},
        {"$set": update_data}
    )
    if result.modified_count == 0:
        existing = await user_collection.find_one({"_id": validate_object_id(id)})
        if not existing:
            raise HTTPException(status_code=404, detail="User not found")
    
    updated_user = await user_collection.find_one({"_id": validate_object_id(id)})
    return serialize_doc(updated_user)

@router.delete("/users/{id}", response_description="Delete user")
async def delete_user(id: str):
    result = await user_collection.delete_one({"_id": validate_object_id(id)})
    if result.deleted_count == 1:
        return {"status": "ok", "message": "User deleted successfully"}
    raise HTTPException(status_code=404, detail="User not found")

# --- Majors CRUD ---
@router.get("/majors", response_description="List all majors", response_model=List[MajorResponse])
async def list_majors():
    majors = []
    async for major in major_collection.find():
        majors.append(serialize_doc(major))
    return majors

@router.get("/majors/{id}", response_description="Get single major", response_model=MajorResponse)
async def get_major(id: str):
    major = await major_collection.find_one({"_id": validate_object_id(id)})
    if major:
        return serialize_doc(major)
    raise HTTPException(status_code=404, detail="Major not found")

@router.post("/majors", response_description="Add new major", response_model=MajorResponse)
async def create_major(major: MajorCreate):
    major_data = major.model_dump()
    major_data["created_at"] = datetime.now()
    # Convert school_id string to ObjectId if present and not None
    if major_data.get("school_id"):
        major_data["school_id"] = validate_object_id(major_data["school_id"])
    new_major = await major_collection.insert_one(major_data)
    created_major = await major_collection.find_one({"_id": new_major.inserted_id})
    return serialize_doc(created_major)

@router.put("/majors/{id}", response_description="Update major", response_model=MajorResponse)
async def update_major(id: str, major: MajorUpdate):
    update_data = {k: v for k, v in major.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    result = await major_collection.update_one(
        {"_id": validate_object_id(id)},
        {"$set": update_data}
    )
    if result.modified_count == 0:
        existing = await major_collection.find_one({"_id": validate_object_id(id)})
        if not existing:
            raise HTTPException(status_code=404, detail="Major not found")
    
    updated_major = await major_collection.find_one({"_id": validate_object_id(id)})
    return serialize_doc(updated_major)

@router.delete("/majors/{id}", response_description="Delete a major")
async def delete_major(id: str):
    result = await major_collection.delete_one({"_id": validate_object_id(id)})
    if result.deleted_count == 1:
        return {"status": "ok", "message": "Major deleted successfully"}
    raise HTTPException(status_code=404, detail="Major not found")

# --- Years CRUD ---
@router.get("/years", response_description="List all years", response_model=List[YearResponse])
async def list_years():
    years = []
    async for year in year_collection.find():
        years.append(serialize_doc(year))
    return years

@router.get("/years/{id}", response_description="Get single year", response_model=YearResponse)
async def get_year(id: str):
    year = await year_collection.find_one({"_id": validate_object_id(id)})
    if year:
        return serialize_doc(year)
    raise HTTPException(status_code=404, detail="Year not found")

@router.post("/years", response_description="Add new year", response_model=YearResponse)
async def create_year(year: YearCreate):
    year_data = year.model_dump()
    year_data["created_at"] = datetime.now()
    # Convert major_id string to ObjectId
    if "major_id" in year_data:
        year_data["major_id"] = validate_object_id(year_data["major_id"])
    new_year = await year_collection.insert_one(year_data)
    created_year = await year_collection.find_one({"_id": new_year.inserted_id})
    return serialize_doc(created_year)

@router.put("/years/{id}", response_description="Update year", response_model=YearResponse)
async def update_year(id: str, year: YearUpdate):
    update_data = {k: v for k, v in year.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    result = await year_collection.update_one(
        {"_id": validate_object_id(id)},
        {"$set": update_data}
    )
    if result.modified_count == 0:
        existing = await year_collection.find_one({"_id": validate_object_id(id)})
        if not existing:
            raise HTTPException(status_code=404, detail="Year not found")
    
    updated_year = await year_collection.find_one({"_id": validate_object_id(id)})
    return serialize_doc(updated_year)

@router.delete("/years/{id}", response_description="Delete a year")
async def delete_year(id: str):
    result = await year_collection.delete_one({"_id": validate_object_id(id)})
    if result.deleted_count == 1:
        return {"status": "ok", "message": "Year deleted successfully"}
    raise HTTPException(status_code=404, detail="Year not found")

# --- Courses CRUD ---
@router.get("/courses", response_description="List all courses", response_model=List[CourseResponse])
async def list_courses():
    courses = []
    async for course in course_collection.find():
        courses.append(serialize_doc(course))
    return courses

@router.get("/courses/{id}", response_description="Get single course", response_model=CourseResponse)
async def get_course(id: str):
    course = await course_collection.find_one({"_id": validate_object_id(id)})
    if course:
        return serialize_doc(course)
    raise HTTPException(status_code=404, detail="Course not found")

@router.post("/courses", response_description="Add new course", response_model=CourseResponse)
async def create_course(course: CourseCreate):
    course_data = course.model_dump()
    course_data["created_at"] = datetime.now()
    # Convert year_id string to ObjectId
    if "year_id" in course_data:
        course_data["year_id"] = validate_object_id(course_data["year_id"])
    # Convert teacher_ids strings to ObjectIds
    if "teacher_ids" in course_data and course_data["teacher_ids"]:
        course_data["teacher_ids"] = [validate_object_id(tid) for tid in course_data["teacher_ids"]]
    new_course = await course_collection.insert_one(course_data)
    created_course = await course_collection.find_one({"_id": new_course.inserted_id})
    return serialize_doc(created_course)

@router.put("/courses/{id}", response_description="Update a course", response_model=CourseResponse)
async def update_course(id: str, course: CourseUpdate):
    update_data = {k: v for k, v in course.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    # Convert teacher_ids strings to ObjectIds if present
    if "teacher_ids" in update_data and update_data["teacher_ids"]:
        update_data["teacher_ids"] = [validate_object_id(tid) for tid in update_data["teacher_ids"]]
    
    result = await course_collection.update_one(
        {"_id": validate_object_id(id)},
        {"$set": update_data}
    )
    if result.modified_count == 0:
        existing = await course_collection.find_one({"_id": validate_object_id(id)})
        if not existing:
            raise HTTPException(status_code=404, detail="Course not found")
    
    updated_course = await course_collection.find_one({"_id": validate_object_id(id)})
    return serialize_doc(updated_course)

@router.delete("/courses/{id}", response_description="Delete a course")
async def delete_course(id: str):
    result = await course_collection.delete_one({"_id": validate_object_id(id)})
    if result.deleted_count == 1:
        return {"status": "ok", "message": "Course deleted successfully"}
    raise HTTPException(status_code=404, detail="Course not found")

# --- Materials CRUD ---
@router.get("/materials", response_description="List all materials", response_model=List[MaterialResponse])
async def list_materials():
    materials = []
    async for material in material_collection.find():
        materials.append(serialize_doc(material))
    return materials

@router.get("/materials/course/{course_id}", response_description="Get materials by course")
async def get_materials_by_course(course_id: str):
    materials = []
    # Convert course_id string to ObjectId for query
    course_obj_id = validate_object_id(course_id)
    async for material in material_collection.find({"course_id": course_obj_id}):
        materials.append(serialize_doc(material))
    return materials

@router.get("/materials/{id}", response_description="Get single material", response_model=MaterialResponse)
async def get_material(id: str):
    material = await material_collection.find_one({"_id": validate_object_id(id)})
    if material:
        return serialize_doc(material)
    raise HTTPException(status_code=404, detail="Material not found")

@router.post("/materials", response_description="Add new material", response_model=MaterialResponse)
async def create_material(material: MaterialCreate):
    material_data = material.model_dump()
    material_data["created_at"] = datetime.now()
    # Convert course_id and teacher_id strings to ObjectIds
    if "course_id" in material_data:
        material_data["course_id"] = validate_object_id(material_data["course_id"])
    if "teacher_id" in material_data:
        material_data["teacher_id"] = validate_object_id(material_data["teacher_id"])
    new_material = await material_collection.insert_one(material_data)
    created_material = await material_collection.find_one({"_id": new_material.inserted_id})
    return serialize_doc(created_material)

@router.post("/upload-material", response_description="Upload material file", response_model=MaterialResponse)
async def upload_material(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    course_id: str = Form(...),
    teacher_id: str = Form(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    material_type: str = Form(...)
):
    """Upload a file for course material and ingest into RAG vector store"""
    # Create uploads directory if it doesn't exist
    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)
    
    # Validate ObjectIds before proceeding
    try:
        course_obj_id = validate_object_id(course_id)
        teacher_obj_id = validate_object_id(teacher_id)
    except HTTPException as e:
        raise HTTPException(status_code=400, detail=f"Invalid ID format: {e.detail}")
    
    # Get course name for RAG context
    course = await course_collection.find_one({"_id": course_obj_id})
    course_name = course.get("name", "Unknown Course") if course else "Unknown Course"
    
    # Generate unique filename
    file_extension = Path(file.filename).suffix.lower() if file.filename else ".bin"
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = upload_dir / unique_filename
    
    # Save file
    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")
    
    # Create material record
    material_id = str(uuid.uuid4())
    material_data = {
        "course_id": course_obj_id,
        "teacher_id": teacher_obj_id,
        "title": title,
        "description": description,
        "file_url": f"/uploads/{unique_filename}",
        "file_name": file.filename,
        "material_type": material_type,
        "created_at": datetime.now()
    }
    
    new_material = await material_collection.insert_one(material_data)
    created_material = await material_collection.find_one({"_id": new_material.inserted_id})
    result = serialize_doc(created_material)
    
    # Ingest PDF into vector store for RAG (in background)
    if PDF_INGESTION_AVAILABLE and file_extension == ".pdf":
        def ingest_pdf_background(
            pdf_path: str, 
            mat_id: str, 
            crs_id: str, 
            crs_name: str, 
            mat_type: str
        ):
            try:
                ingestion_tool = PDFIngestionTool()
                ingestion_result = ingestion_tool.ingest_pdf(
                    file_path=pdf_path,
                    course_id=crs_id,
                    course_name=crs_name,
                    material_id=mat_id,
                    material_type=mat_type
                )
                print(f"✅ PDF Ingested: {ingestion_result.file_name} - {ingestion_result.total_chunks} chunks")
            except Exception as e:
                print(f"❌ PDF Ingestion failed: {e}")
        
        background_tasks.add_task(
            ingest_pdf_background,
            str(file_path),
            result["id"],  # Use the MongoDB ID as material_id
            course_id,
            course_name,
            material_type
        )
    
    return result


@router.post("/materials/{id}/ingest", response_description="Ingest material into RAG system")
async def ingest_material(id: str, background_tasks: BackgroundTasks):
    """Manually trigger PDF ingestion for an existing material"""
    if not PDF_INGESTION_AVAILABLE:
        raise HTTPException(status_code=503, detail="PDF ingestion not available")
    
    material = await material_collection.find_one({"_id": validate_object_id(id)})
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    
    # Get file path from file_url
    file_url = material.get("file_url", "")
    if not file_url.startswith("/uploads/"):
        raise HTTPException(status_code=400, detail="Invalid file URL")
    
    file_path = Path(file_url.lstrip("/"))
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")
    
    if not str(file_path).lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files can be ingested")
    
    # Get course info
    course = await course_collection.find_one({"_id": material.get("course_id")})
    course_name = course.get("name", "Unknown Course") if course else "Unknown Course"
    course_id = str(material.get("course_id", ""))
    
    def ingest_pdf_background(pdf_path: str, mat_id: str, crs_id: str, crs_name: str, mat_type: str):
        try:
            ingestion_tool = PDFIngestionTool()
            ingestion_result = ingestion_tool.ingest_pdf(
                file_path=pdf_path,
                course_id=crs_id,
                course_name=crs_name,
                material_id=mat_id,
                material_type=mat_type
            )
            print(f"✅ PDF Re-ingested: {ingestion_result.file_name} - {ingestion_result.total_chunks} chunks")
        except Exception as e:
            print(f"❌ PDF Re-ingestion failed: {e}")
    
    background_tasks.add_task(
        ingest_pdf_background,
        str(file_path),
        id,
        course_id,
        course_name,
        material.get("material_type", "pdf")
    )
    
    return {"status": "ok", "message": "PDF ingestion started in background"}


@router.post("/courses/{course_id}/ingest-all-materials", response_description="Ingest all course materials into RAG")
async def ingest_all_course_materials(course_id: str, background_tasks: BackgroundTasks):
    """Ingest all PDF materials for a course into the RAG vector store"""
    if not PDF_INGESTION_AVAILABLE:
        raise HTTPException(status_code=503, detail="PDF ingestion not available")
    
    course = await course_collection.find_one({"_id": validate_object_id(course_id)})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    course_name = course.get("name", "Unknown Course")
    
    # Get all materials for the course
    materials = []
    async for material in material_collection.find({"course_id": validate_object_id(course_id)}):
        materials.append(material)
    
    if not materials:
        return {"status": "ok", "message": "No materials found for this course", "count": 0}
    
    pdf_count = 0
    for material in materials:
        file_url = material.get("file_url", "")
        if not file_url.startswith("/uploads/") or not file_url.lower().endswith(".pdf"):
            continue
        
        file_path = Path(file_url.lstrip("/"))
        if not file_path.exists():
            continue
        
        def ingest_pdf_background(pdf_path: str, mat_id: str, crs_id: str, crs_name: str, mat_type: str):
            try:
                ingestion_tool = PDFIngestionTool()
                result = ingestion_tool.ingest_pdf(
                    file_path=pdf_path,
                    course_id=crs_id,
                    course_name=crs_name,
                    material_id=mat_id,
                    material_type=mat_type
                )
                print(f"✅ Batch ingested: {result.file_name} - {result.total_chunks} chunks")
            except Exception as e:
                print(f"❌ Batch ingestion failed for {pdf_path}: {e}")
        
        background_tasks.add_task(
            ingest_pdf_background,
            str(file_path),
            str(material["_id"]),
            course_id,
            course_name,
            material.get("material_type", "pdf")
        )
        pdf_count += 1
    
    return {
        "status": "ok", 
        "message": f"Started ingesting {pdf_count} PDF materials in background",
        "count": pdf_count
    }


@router.put("/materials/{id}", response_description="Update material", response_model=MaterialResponse)
async def update_material(id: str, material: MaterialUpdate):
    update_data = {k: v for k, v in material.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    result = await material_collection.update_one(
        {"_id": validate_object_id(id)},
        {"$set": update_data}
    )
    if result.modified_count == 0:
        existing = await material_collection.find_one({"_id": validate_object_id(id)})
        if not existing:
            raise HTTPException(status_code=404, detail="Material not found")
    
    updated_material = await material_collection.find_one({"_id": validate_object_id(id)})
    return serialize_doc(updated_material)

@router.delete("/materials/{id}", response_description="Delete material")
async def delete_material(id: str):
    result = await material_collection.delete_one({"_id": validate_object_id(id)})
    if result.deleted_count == 1:
        return {"status": "ok", "message": "Material deleted successfully"}
    raise HTTPException(status_code=404, detail="Material not found")

# --- Learning Paths ---
@router.get("/learning-paths/student/{student_id}", response_description="Get student learning paths")
async def get_student_learning_paths(student_id: str):
    paths = []
    async for path in learning_path_collection.find({"student_id": student_id}):
        paths.append(serialize_doc(path))
    return paths

@router.post("/learning-paths/generate", response_description="Generate Learning Path")
async def generate_learning_path(data: dict = Body(...)):
    # Mock AI Generation - In production, this would call an AI service
    student_id = data.get("student_id")
    course_id = data.get("course_id")
    resource_ids = data.get("resource_ids", [])
    
    # Create learning path structure
    path_data = {
        "student_id": student_id,
        "course_id": course_id,
        "based_on_resources": resource_ids,
        "chapters": [
            {
                "title": "Chapter 1: Introduction",
                "is_locked": False,
                "nodes": [
                    {"id": "1", "title": "Getting Started", "type": "lesson", "is_locked": False, "is_completed": False},
                    {"id": "2", "title": "Basic Concepts", "type": "lesson", "is_locked": False, "is_completed": False},
                    {"id": "3", "title": "Chapter 1 Quiz", "type": "quiz", "is_locked": True, "is_completed": False}
                ]
            },
            {
                "title": "Chapter 2: Advanced Topics",
                "is_locked": True,
                "nodes": [
                    {"id": "4", "title": "Advanced Lesson 1", "type": "lesson", "is_locked": True, "is_completed": False},
                    {"id": "5", "title": "Checkpoint", "type": "checkpoint", "is_locked": True, "is_completed": False}
                ]
            }
        ],
        "current_node_id": "1",
        "created_at": datetime.now()
    }
    
    new_path = await learning_path_collection.insert_one(path_data)
    created_path = await learning_path_collection.find_one({"_id": new_path.inserted_id})
    return serialize_doc(created_path)

@router.put("/learning-paths/{id}/progress", response_description="Update learning path progress")
async def update_learning_path_progress(id: str, data: dict = Body(...)):
    """Update node completion status and unlock next nodes"""
    node_id = data.get("node_id")
    is_completed = data.get("is_completed", True)
    
    # Fetch the path
    path = await learning_path_collection.find_one({"_id": validate_object_id(id)})
    if not path:
        raise HTTPException(status_code=404, detail="Learning path not found")
    
    # Update the specific node
    chapters = path.get("chapters", [])
    for chapter in chapters:
        for node in chapter.get("nodes", []):
            if node.get("id") == node_id:
                node["is_completed"] = is_completed
                # Unlock next node logic could be added here
    
    # Update the path
    await learning_path_collection.update_one(
        {"_id": validate_object_id(id)},
        {"$set": {"chapters": chapters, "current_node_id": node_id}}
    )
    
    updated_path = await learning_path_collection.find_one({"_id": validate_object_id(id)})
    return serialize_doc(updated_path)
