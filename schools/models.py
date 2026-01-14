from typing import List, Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v, values=None):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema, handler):
        json_schema = handler(core_schema)
        json_schema.update(type="string")
        return json_schema

class MongoBaseModel(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class School(MongoBaseModel):
    name: str = Field(..., description="Name of the school")
    email: EmailStr = Field(..., description="Contact email of the school")
    location: str = Field(..., description="Physical address or location")
    phone: str = Field(..., description="Contact phone number")
    website: Optional[str] = Field(None, description="School website URL")

class Major(MongoBaseModel):
    school_id: PyObjectId = Field(..., description="Reference to the School")
    name: str = Field(..., description="Name of the major")
    description: str = Field(..., description="Detailed description of the major")
    code: str = Field(..., description="Unique code for the major (e.g., CS101)")
    department: Optional[str] = Field(None, description="Department this major belongs to")

class Year(MongoBaseModel):
    major_id: PyObjectId = Field(..., description="Reference to the Major")
    name: str = Field(..., description="Name of the year/level (e.g., Freshman, Year 1)")
    description: Optional[str] = Field(None, description="Description of the academic level")
    level_order: int = Field(..., description="Numeric order of the level (e.g., 1 for First Year)")

class Teacher(MongoBaseModel):
    name: str = Field(..., description="Full name of the teacher")
    email: EmailStr = Field(..., description="Email address")
    specialization: Optional[str] = Field(None, description="Subject specialization")
    phone: Optional[str] = Field(None, description="Contact number")

class Course(MongoBaseModel):
    year_id: PyObjectId = Field(..., description="Reference to the Year")
    name: str = Field(..., description="Name of the course")
    description: Optional[str] = Field(None, description="Course content description")
    teacher_ids: List[PyObjectId] = Field(default_factory=list, description="List of teachers teaching this course")
    credits: Optional[int] = Field(None, description="Number of credits for this course")

class Student(MongoBaseModel):
    school_id: PyObjectId = Field(..., description="Reference to the School")
    name: str = Field(..., description="Full name of the student")
    email: EmailStr = Field(..., description="Student email")
    course_ids: List[PyObjectId] = Field(default_factory=list, description="List of enrolled courses")
    date_of_birth: Optional[datetime] = Field(None, description="Student's date of birth")
    address: Optional[str] = Field(None, description="Residential address")

# New Models for Roles and User Features

class MaterialType(str, Enum):
    EXAM = "exam"
    MOCK_EXAM = "mock_exam"
    LAB = "lab"
    RESOURCE = "resource"
    EXERCISE = "exercise"

class Admin(MongoBaseModel):
    name: str = Field(..., description="Administrator name")
    email: EmailStr = Field(..., description="Administrator email")

class Responsible(MongoBaseModel):
    school_id: PyObjectId = Field(..., description="School this person is responsible for")
    name: str = Field(..., description="Responsible person name")
    email: EmailStr = Field(..., description="Responsible person email")

class CourseMaterial(MongoBaseModel):
    course_id: PyObjectId = Field(..., description="Reference to the Course")
    teacher_id: PyObjectId = Field(..., description="Reference to the Teacher who uploaded it")
    title: str = Field(..., description="Title of the material")
    description: Optional[str] = Field(None, description="Description")
    file_url: str = Field(..., description="URL to the file")
    material_type: MaterialType = Field(..., description="Type of material")

class StudentNote(MongoBaseModel):
    student_id: PyObjectId = Field(..., description="Reference to Student")
    course_id: PyObjectId = Field(..., description="Reference to Course")
    title: str = Field(..., description="Note title")
    content: str = Field(..., description="Markdown or text content of the note")

class StudentFlashcardDeck(MongoBaseModel):
    student_id: PyObjectId = Field(..., description="Reference to Student")
    course_id: PyObjectId = Field(..., description="Reference to Course")
    title: str = Field(..., description="Deck title")
    cards: List[dict] = Field(default_factory=list, description="List of {front, back} dictionaries")

class StudentQuiz(MongoBaseModel):
    student_id: PyObjectId = Field(..., description="Reference to Student")
    course_id: PyObjectId = Field(..., description="Reference to Course")
    questions: List[dict] = Field(..., description="List of generated questions")
    score: Optional[float] = Field(None, description="Quiz score")

class StudentMockExam(MongoBaseModel):
    student_id: PyObjectId = Field(..., description="Reference to Student")
    course_id: PyObjectId = Field(..., description="Reference to Course")
    generated_content: dict = Field(..., description="The generated exam content")
    score: Optional[float] = Field(None, description="Exam score")

class LearningNode(BaseModel):
    id: str = Field(..., description="Unique ID for the node")
    title: str = Field(..., description="Node title")
    type: str = Field(..., description="lesson, quiz, or checkpoint")
    is_locked: bool = Field(default=True, description="Is this node locked?")
    is_completed: bool = Field(default=False, description="Is this node completed?")

class LearningChapter(BaseModel):
    title: str = Field(..., description="Chapter title")
    nodes: List[LearningNode] = Field(..., description="Nodes in this chapter")
    is_locked: bool = Field(default=True, description="Is the chapter locked?")

class StudentLearningPath(MongoBaseModel):
    student_id: PyObjectId = Field(..., description="Reference to Student")
    course_id: PyObjectId = Field(..., description="Reference to Course")
    based_on_resources: List[PyObjectId] = Field(..., description="List of Resource IDs used to generate this path")
    chapters: List[LearningChapter] = Field(..., description="Generated chapters structure")
    current_node_id: Optional[str] = Field(None, description="ID of the current active node")

class LabSubmission(MongoBaseModel):
    student_id: PyObjectId = Field(..., description="Reference to Student")
    lab_material_id: PyObjectId = Field(..., description="Reference to the Lab CourseMaterial")
    file_url: str = Field(..., description="Submitted file URL")
    status: str = Field(default="submitted", description="Status: submitted, graded, etc.")
    grade: Optional[float] = Field(None, description="Grade received")
