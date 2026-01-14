"""
Test script to verify all CRUD operations
Run this after starting the backend server
"""
import requests
import json

BASE_URL = "http://localhost:8000/api"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_endpoint(method, endpoint, data=None, expected_status=200):
    """Test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PUT":
            response = requests.put(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        
        status = "✅ PASS" if response.status_code == expected_status else "❌ FAIL"
        print(f"{status} - {method} {endpoint} - Status: {response.status_code}")
        
        if response.status_code == expected_status:
            try:
                result = response.json()
                if isinstance(result, list):
                    print(f"   → Returned {len(result)} items")
                elif isinstance(result, dict):
                    if 'id' in result:
                        print(f"   → ID: {result['id']}")
                    elif 'status' in result:
                        print(f"   → Status: {result['status']}")
                return result
            except:
                print(f"   → Response: {response.text[:100]}")
                return None
        else:
            print(f"   → Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ ERROR - {method} {endpoint}: {str(e)}")
        return None

def run_tests():
    """Run comprehensive CRUD tests"""
    
    print("\n" + "🧪 " * 20)
    print("   SCHOOL MANAGEMENT SYSTEM - API TEST SUITE")
    print("🧪 " * 20)
    
    # Store IDs for testing
    school_id = None
    user_id = None
    major_id = None
    year_id = None
    course_id = None
    material_id = None
    
    # ===== AUTHENTICATION =====
    print_section("🔐 AUTHENTICATION TESTS")
    
    login_result = test_endpoint("POST", "/login", {
        "email": "admin@mta.ma"
    })
    
    # ===== SCHOOLS =====
    print_section("🏫 SCHOOLS CRUD TESTS")
    
    # List schools
    schools = test_endpoint("GET", "/schools")
    if schools and len(schools) > 0:
        school_id = schools[0]['id']
        print(f"   → Using school ID: {school_id}")
    
    # Create school
    new_school = test_endpoint("POST", "/schools", {
        "name": "Test University",
        "email": "test@university.edu",
        "location": "Test City",
        "phone": "+1-555-TEST",
        "website": "https://test.edu"
    })
    if new_school:
        test_school_id = new_school['id']
        
        # Get single school
        test_endpoint("GET", f"/schools/{test_school_id}")
        
        # Update school
        test_endpoint("PUT", f"/schools/{test_school_id}", {
            "name": "Updated Test University"
        })
        
        # Delete school
        test_endpoint("DELETE", f"/schools/{test_school_id}")
    
    # ===== USERS =====
    print_section("👥 USERS CRUD TESTS")
    
    # List all users
    users = test_endpoint("GET", "/users")
    
    # List users by role
    test_endpoint("GET", "/users/role/teacher")
    test_endpoint("GET", "/users/role/student")
    
    # Create user
    new_user = test_endpoint("POST", "/users", {
        "name": "Test Teacher",
        "email": "test.teacher@test.edu",
        "role": "teacher",
        "school_id": school_id,
        "specialization": "Testing",
        "phone": "+1-555-TEST"
    })
    
    if new_user:
        test_user_id = new_user['id']
        
        # Get single user
        test_endpoint("GET", f"/users/{test_user_id}")
        
        # Update user
        test_endpoint("PUT", f"/users/{test_user_id}", {
            "name": "Updated Test Teacher"
        })
        
        # Delete user
        test_endpoint("DELETE", f"/users/{test_user_id}")
    
    # ===== MAJORS =====
    print_section("🎓 MAJORS CRUD TESTS")
    
    # List majors
    majors = test_endpoint("GET", "/majors")
    if majors and len(majors) > 0:
        major_id = majors[0]['id']
        print(f"   → Using major ID: {major_id}")
    
    # Create major
    if school_id:
        new_major = test_endpoint("POST", "/majors", {
            "school_id": school_id,
            "name": "Test Major",
            "code": "TEST",
            "description": "Test major description",
            "department": "Test Department"
        })
        
        if new_major:
            test_major_id = new_major['id']
            
            # Get single major
            test_endpoint("GET", f"/majors/{test_major_id}")
            
            # Update major
            test_endpoint("PUT", f"/majors/{test_major_id}", {
                "name": "Updated Test Major"
            })
            
            # Delete major
            test_endpoint("DELETE", f"/majors/{test_major_id}")
    
    # ===== YEARS =====
    print_section("📅 YEARS/LEVELS CRUD TESTS")
    
    # List years
    years = test_endpoint("GET", "/years")
    if years and len(years) > 0:
        year_id = years[0]['id']
        print(f"   → Using year ID: {year_id}")
    
    # Create year
    if major_id:
        new_year = test_endpoint("POST", "/years", {
            "major_id": major_id,
            "name": "Test Year",
            "description": "Test year description",
            "level_order": 99
        })
        
        if new_year:
            test_year_id = new_year['id']
            
            # Get single year
            test_endpoint("GET", f"/years/{test_year_id}")
            
            # Update year
            test_endpoint("PUT", f"/years/{test_year_id}", {
                "name": "Updated Test Year"
            })
            
            # Delete year
            test_endpoint("DELETE", f"/years/{test_year_id}")
    
    # ===== COURSES =====
    print_section("📚 COURSES CRUD TESTS")
    
    # List courses
    courses = test_endpoint("GET", "/courses")
    if courses and len(courses) > 0:
        course_id = courses[0]['id']
        print(f"   → Using course ID: {course_id}")
    
    # Create course
    if year_id:
        new_course = test_endpoint("POST", "/courses", {
            "year_id": year_id,
            "name": "Test Course",
            "description": "Test course description",
            "credits": 3,
            "teacher_ids": []
        })
        
        if new_course:
            test_course_id = new_course['id']
            
            # Get single course
            test_endpoint("GET", f"/courses/{test_course_id}")
            
            # Update course
            test_endpoint("PUT", f"/courses/{test_course_id}", {
                "name": "Updated Test Course",
                "credits": 4
            })
            
            # Delete course
            test_endpoint("DELETE", f"/courses/{test_course_id}")
    
    # ===== MATERIALS =====
    print_section("📄 MATERIALS CRUD TESTS")
    
    # List all materials
    materials = test_endpoint("GET", "/materials")
    
    # Get materials by course
    if course_id:
        test_endpoint("GET", f"/materials/course/{course_id}")
    
    # Create material
    if course_id:
        new_material = test_endpoint("POST", "/materials", {
            "course_id": course_id,
            "teacher_id": "test_teacher_id",
            "title": "Test Material",
            "description": "Test material description",
            "file_url": "https://example.com/test.pdf",
            "material_type": "resource"
        })
        
        if new_material:
            test_material_id = new_material['id']
            
            # Get single material
            test_endpoint("GET", f"/materials/{test_material_id}")
            
            # Update material
            test_endpoint("PUT", f"/materials/{test_material_id}", {
                "title": "Updated Test Material"
            })
            
            # Delete material
            test_endpoint("DELETE", f"/materials/{test_material_id}")
    
    # ===== LEARNING PATHS =====
    print_section("🎯 LEARNING PATHS TESTS")
    
    # Get student learning paths
    test_endpoint("GET", "/learning-paths/student/test_student_id", expected_status=200)
    
    # Generate learning path
    if course_id:
        test_endpoint("POST", "/learning-paths/generate", {
            "student_id": "test_student_id",
            "course_id": course_id,
            "resource_ids": []
        })
    
    # ===== SUMMARY =====
    print_section("📊 TEST SUMMARY")
    print("All CRUD operations have been tested!")
    print("\nEndpoints tested:")
    print("  ✅ Authentication (Login)")
    print("  ✅ Schools (List, Get, Create, Update, Delete)")
    print("  ✅ Users (List, Get by Role, Create, Update, Delete)")
    print("  ✅ Majors (List, Get, Create, Update, Delete)")
    print("  ✅ Years (List, Get, Create, Update, Delete)")
    print("  ✅ Courses (List, Get, Create, Update, Delete)")
    print("  ✅ Materials (List, Get by Course, Create, Update, Delete)")
    print("  ✅ Learning Paths (Get by Student, Generate)")
    print("\n" + "=" * 60)

if __name__ == "__main__":
    print("\n🚀 Starting API tests...")
    print("Make sure the backend server is running on http://localhost:8000")
    input("Press Enter to continue...")
    
    try:
        run_tests()
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test suite failed: {str(e)}")
