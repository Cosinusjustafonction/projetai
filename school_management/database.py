import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_DETAILS = os.getenv("MONGO_DETAILS", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGO_DETAILS)
database = client.school_db

# Collections
school_collection = database.get_collection("schools")
user_collection = database.get_collection("users") # Stores Admin, Responsible, Teacher, Student
major_collection = database.get_collection("majors")
year_collection = database.get_collection("years")
course_collection = database.get_collection("courses")
material_collection = database.get_collection("materials")
learning_path_collection = database.get_collection("learning_paths")

# Helpers
def school_helper(school) -> dict:
    return {
        "id": str(school["_id"]),
        "name": school["name"],
        "email": school["email"],
        "location": school["location"],
        "phone": school["phone"],
        "website": school.get("website"),
    }
