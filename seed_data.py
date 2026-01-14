import asyncio
from datetime import datetime
from school_management.database import (
    school_collection, 
    user_collection, 
    major_collection, 
    year_collection, 
    course_collection 
)
from schools.models import School, Admin, Responsible, Teacher, Student, Major, Year, Course
from bson import ObjectId

async def seed_data():
    print("🌱 Seeding Data...")

    # 1. Clear Collections (Optional, for clean slate)
    await school_collection.delete_many({})
    await user_collection.delete_many({})
    await major_collection.delete_many({})
    await year_collection.delete_many({})
    await course_collection.delete_many({})

    # 2. Create School
    school_data = {
        "name": "Moroccan Tech Academy",
        "email": "info@mta.ma",
        "location": "Casablanca",
        "phone": "+212 600 000 000",
        "website": "https://mta.ma"
    }
    # Validate with Pydantic first
    school = School(**school_data)
    # Insert raw dict (exclude unset _id)
    res = await school_collection.insert_one(school.model_dump(by_alias=True, exclude=["id"]))
    school_id = res.inserted_id
    print(f"✅ Created School: {school.name} (ID: {school_id})")

    # 3. Create Users
    # 3a. Admin

    admin = {
        "name": "Ilyass Admin", 
        "email": "admin@mta.ma", 
        "password": "admin", 
        "role": "admin",
        "created_at": datetime.now()
    } 
    # Usually we hash passwords, but user asked for simple accounts/credentials
    await user_collection.insert_one(admin)
    print(f"👤 Created Admin: {admin['email']} / {admin['password']}")

    # 3b. Responsible
    resp = {
        "name": "Mr. Responsible", 
        "email": "resp@mta.ma", 
        "password": "resp", 
        "role": "responsible",
        "school_id": school_id,
        "created_at": datetime.now()
    }
    await user_collection.insert_one(resp)
    print(f"👤 Created Responsible: {resp['email']} / {resp['password']}")

    # 4. Create Major & Year
    major = Major(
        school_id=school_id,
        name="Computer Science",
        description="Software Engineering & AI",
        code="CS",
        department="IT"
    )
    res = await major_collection.insert_one(major.model_dump(by_alias=True, exclude=["id"]))
    major_id = res.inserted_id

    year1 = Year(
        major_id=major_id,
        name="First Year",
        level_order=1
    )
    res = await year_collection.insert_one(year1.model_dump(by_alias=True, exclude=["id"]))
    year_id = res.inserted_id

    # 5. Create Teacher & Course
    teacher = {
        "name": "Prof. AI", 
        "email": "teacher@mta.ma", 
        "password": "teacher", 
        "role": "teacher",
        "specialization": "Artificial Intelligence",
        "created_at": datetime.now()
    }
    res = await user_collection.insert_one(teacher)
    teacher_id = res.inserted_id
    print(f"👤 Created Teacher: {teacher['email']} / {teacher['password']}")

    # Add more teachers
    teacher2 = {
        "name": "Prof. Web Dev",
        "email": "teacher2@mta.ma",
        "password": "teacher",
        "role": "teacher",
        "specialization": "Web Development",
        "created_at": datetime.now()
    }
    res2 = await user_collection.insert_one(teacher2)
    teacher2_id = res2.inserted_id
    print(f"👤 Created Teacher: {teacher2['email']} / {teacher2['password']}")

    teacher3 = {
        "name": "Prof. Data Science",
        "email": "teacher3@mta.ma",
        "password": "teacher",
        "role": "teacher",
        "specialization": "Data Science",
        "created_at": datetime.now()
    }
    res3 = await user_collection.insert_one(teacher3)
    teacher3_id = res3.inserted_id
    print(f"👤 Created Teacher: {teacher3['email']} / {teacher3['password']}")

    course = Course(
        year_id=year_id,
        name="Intro to Python",
        description="Basics of Python Programming",
        teacher_ids=[teacher_id], # Storing as ObjectId
        credits=4
    )
    res = await course_collection.insert_one(course.model_dump(by_alias=True, exclude=["id"]))
    course_id = res.inserted_id
    print(f"📘 Created Course: {course.name}")

    # Add more courses
    course2 = Course(
        year_id=year_id,
        name="Web Development",
        description="HTML, CSS, JavaScript & React",
        teacher_ids=[teacher2_id],
        credits=5
    )
    res = await course_collection.insert_one(course2.model_dump(by_alias=True, exclude=["id"]))
    course2_id = res.inserted_id
    print(f"📘 Created Course: {course2.name}")

    course3 = Course(
        year_id=year_id,
        name="Data Structures",
        description="Algorithms and Data Structures",
        teacher_ids=[teacher3_id],
        credits=4
    )
    res = await course_collection.insert_one(course3.model_dump(by_alias=True, exclude=["id"]))
    course3_id = res.inserted_id
    print(f"📘 Created Course: {course3.name}")

    # 6. Create Students
    student = {
        "name": "Student One", 
        "email": "student@mta.ma", 
        "password": "student", 
        "role": "student",
        "school_id": school_id,
        "course_ids": [course_id],
        "created_at": datetime.now()
    }
    await user_collection.insert_one(student)
    print(f"👤 Created Student: {student['email']} / {student['password']}")

    # Add more students
    students_data = [
        {
            "name": "Alice Johnson",
            "email": "alice@mta.ma",
            "password": "student",
            "role": "student",
            "school_id": school_id,
            "course_ids": [course_id, course2_id],
            "created_at": datetime.now()
        },
        {
            "name": "Bob Smith",
            "email": "bob@mta.ma",
            "password": "student",
            "role": "student",
            "school_id": school_id,
            "course_ids": [course_id, course3_id],
            "created_at": datetime.now()
        },
        {
            "name": "Charlie Brown",
            "email": "charlie@mta.ma",
            "password": "student",
            "role": "student",
            "school_id": school_id,
            "course_ids": [course2_id, course3_id],
            "created_at": datetime.now()
        },
        {
            "name": "Diana Prince",
            "email": "diana@mta.ma",
            "password": "student",
            "role": "student",
            "school_id": school_id,
            "course_ids": [course_id, course2_id, course3_id],
            "created_at": datetime.now()
        },
        {
            "name": "Ethan Hunt",
            "email": "ethan@mta.ma",
            "password": "student",
            "role": "student",
            "school_id": school_id,
            "course_ids": [course_id],
            "created_at": datetime.now()
        }
    ]
    
    for student_data in students_data:
        await user_collection.insert_one(student_data)
        print(f"👤 Created Student: {student_data['email']} / {student_data['password']}")
    
    print("\n✅ Seeding Complete!")

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(seed_data())
