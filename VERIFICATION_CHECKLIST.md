# ✅ Integration Verification Checklist

Use this checklist to verify that all features are working correctly.

## Prerequisites
- [ ] MongoDB is running
- [ ] Python dependencies installed (`pip install -r requirements.txt`)
- [ ] Node.js dependencies installed (`cd frontend && npm install`)
- [ ] Database seeded (`python seed_data.py`)

## Backend Verification

### Server Starting
- [ ] Backend starts without errors: `python -m uvicorn main:app --reload`
- [ ] Can access: http://localhost:8000
- [ ] Can access API docs: http://localhost:8000/docs
- [ ] Root endpoint returns welcome message

### Authentication
- [ ] Can login with: `admin@mta.ma`
- [ ] Returns user object with role

### Schools Endpoints
- [ ] GET `/api/schools` - Returns list of schools
- [ ] POST `/api/schools` - Creates new school
- [ ] GET `/api/schools/{id}` - Returns single school
- [ ] PUT `/api/schools/{id}` - Updates school
- [ ] DELETE `/api/schools/{id}` - Deletes school

### Users Endpoints
- [ ] GET `/api/users` - Returns all users
- [ ] GET `/api/users/role/teacher` - Returns only teachers
- [ ] POST `/api/users` - Creates new user
- [ ] PUT `/api/users/{id}` - Updates user
- [ ] DELETE `/api/users/{id}` - Deletes user

### Majors Endpoints
- [ ] GET `/api/majors` - Returns all majors
- [ ] POST `/api/majors` - Creates major
- [ ] PUT `/api/majors/{id}` - Updates major
- [ ] DELETE `/api/majors/{id}` - Deletes major

### Years Endpoints
- [ ] GET `/api/years` - Returns all years
- [ ] POST `/api/years` - Creates year
- [ ] PUT `/api/years/{id}` - Updates year
- [ ] DELETE `/api/years/{id}` - Deletes year

### Courses Endpoints
- [ ] GET `/api/courses` - Returns all courses
- [ ] POST `/api/courses` - Creates course
- [ ] PUT `/api/courses/{id}` - Updates course (including teacher assignment)
- [ ] DELETE `/api/courses/{id}` - Deletes course

### Materials Endpoints
- [ ] GET `/api/materials` - Returns all materials
- [ ] GET `/api/materials/course/{course_id}` - Returns course materials
- [ ] POST `/api/materials` - Creates material
- [ ] PUT `/api/materials/{id}` - Updates material
- [ ] DELETE `/api/materials/{id}` - Deletes material

### Learning Paths Endpoints
- [ ] GET `/api/learning-paths/student/{student_id}` - Returns paths
- [ ] POST `/api/learning-paths/generate` - Generates new path
- [ ] PUT `/api/learning-paths/{id}/progress` - Updates progress

## Frontend Verification

### Server Starting
- [ ] Frontend starts: `cd frontend && npm run dev`
- [ ] Can access: http://localhost:3000
- [ ] No console errors

### Login Page (`/login`)
- [ ] Can enter email
- [ ] Login button works
- [ ] Redirects after login

### Admin Dashboard (`/admin`)
- [ ] Displays school count
- [ ] Displays user count
- [ ] Can switch between Schools and Users tabs
- [ ] **Schools Tab:**
  - [ ] Lists all schools
  - [ ] "Add School" button opens modal
  - [ ] Can create new school
  - [ ] Modal closes after creation
  - [ ] New school appears in list
- [ ] **Users Tab:**
  - [ ] Lists all users
  - [ ] Shows user roles

### Responsible Dashboard (`/responsible`)
- [ ] Can switch between Majors, Levels, Courses, Teachers tabs
- [ ] **Majors Tab:**
  - [ ] Lists all majors
  - [ ] "Add major" button opens modal
  - [ ] Can create new major
  - [ ] Delete button works with confirmation
  - [ ] Major deleted from list
- [ ] **Levels Tab:**
  - [ ] Lists all years/levels
  - [ ] Can create new level
  - [ ] Can delete level
- [ ] **Courses Tab:**
  - [ ] Lists all courses
  - [ ] Shows "Linked" badge if teachers assigned
  - [ ] Can create new course
  - [ ] Edit button opens modal
  - [ ] Can assign teachers to course
  - [ ] Can delete course
- [ ] **Teachers Tab:**
  - [ ] Lists all teachers
  - [ ] Shows teacher email

### Teacher Dashboard (`/teacher`)
- [ ] Lists assigned courses
- [ ] Can select a course
- [ ] **After selecting course:**
  - [ ] Shows course name
  - [ ] Back button works
  - [ ] Can switch tabs: Resources, Labs, Exercises, Past Exams
  - [ ] Upload button opens modal
  - [ ] **Upload Modal:**
    - [ ] Can enter title
    - [ ] Can enter description
    - [ ] Can enter file URL
    - [ ] Can submit form
  - [ ] **Material List:**
    - [ ] Shows uploaded materials filtered by tab
    - [ ] Shows "No items" when empty
    - [ ] Can click "View File" link
    - [ ] Delete button works

### Student Learn Page (`/learn`)
- [ ] Shows learning path structure
- [ ] Displays chapters
- [ ] Shows completion progress
- [ ] **Nodes:**
  - [ ] Completed nodes show checkmark (yellow)
  - [ ] Active nodes show star (green)
  - [ ] Locked nodes show lock (gray)
  - [ ] "START" badge appears on active node
  - [ ] Can click unlocked nodes
- [ ] Guidebook button present

## API Client Verification

Check `frontend/lib/api.ts` has all methods:
- [ ] `login(email)`
- [ ] `getSchools()`, `createSchool()`, `updateSchool()`, `deleteSchool()`
- [ ] `getUsers()`, `getUsersByRole()`, `createUser()`, `updateUser()`, `deleteUser()`
- [ ] `getMajors()`, `createMajor()`, `updateMajor()`, `deleteMajor()`
- [ ] `getYears()`, `createYear()`, `updateYear()`, `deleteYear()`
- [ ] `getCourses()`, `createCourse()`, `updateCourse()`, `deleteCourse()`
- [ ] `getMaterials()`, `getMaterialsByCourse()`, `createMaterial()`, `updateMaterial()`, `deleteMaterial()`
- [ ] `getStudentLearningPaths()`, `generateLearningPath()`, `updateLearningPathProgress()`

## Integration Tests

Run the test script:
```bash
python test_api.py
```

- [ ] All tests pass
- [ ] No errors in console
- [ ] All CRUD operations work

## Data Flow Verification

### Create Flow (Admin creates school)
1. [ ] Admin opens `/admin`
2. [ ] Clicks "Add School"
3. [ ] Fills form
4. [ ] Submits
5. [ ] Frontend calls `API.createSchool(data)`
6. [ ] API calls `POST /api/schools`
7. [ ] Backend validates with Pydantic
8. [ ] Backend saves to MongoDB
9. [ ] Backend returns created school
10. [ ] Frontend updates list
11. [ ] New school appears

### Update Flow (Responsible edits course)
1. [ ] Responsible opens `/responsible?tab=courses`
2. [ ] Clicks edit on a course
3. [ ] Modifies data
4. [ ] Submits
5. [ ] Frontend calls `API.updateCourse(id, data)`
6. [ ] API calls `PUT /api/courses/{id}`
7. [ ] Backend updates MongoDB
8. [ ] Backend returns updated course
9. [ ] Frontend refreshes list
10. [ ] Changes appear

### Delete Flow (Teacher deletes material)
1. [ ] Teacher opens course in `/teacher`
2. [ ] Clicks delete on material
3. [ ] Confirms deletion
4. [ ] Frontend calls `API.deleteMaterial(id)`
5. [ ] API calls `DELETE /api/materials/{id}`
6. [ ] Backend deletes from MongoDB
7. [ ] Backend returns success
8. [ ] Frontend refreshes list
9. [ ] Material removed

### Read Flow (Student views learning path)
1. [ ] Student opens `/learn`
2. [ ] Frontend calls `API.getStudentLearningPaths(studentId)`
3. [ ] API calls `GET /api/learning-paths/student/{studentId}`
4. [ ] Backend queries MongoDB
5. [ ] Backend returns path data
6. [ ] Frontend renders path
7. [ ] Student sees chapters and nodes

## Error Handling Verification

- [ ] Invalid ID returns 404
- [ ] Missing required fields returns 400
- [ ] Duplicate email returns 400
- [ ] Backend errors show in frontend
- [ ] Frontend shows error messages
- [ ] Confirmation dialogs work

## Performance Check

- [ ] Pages load quickly (<1s)
- [ ] No console warnings
- [ ] No memory leaks
- [ ] Smooth transitions
- [ ] Responsive on mobile

## Documentation Verification

- [ ] README.md is complete
- [ ] API_DOCUMENTATION.md covers all endpoints
- [ ] IMPLEMENTATION_SUMMARY.md lists all changes
- [ ] Code has comments where needed

## Final Verification

- [ ] All backend routes work
- [ ] All frontend pages load
- [ ] All CRUD operations functional
- [ ] Data persists in database
- [ ] No breaking errors
- [ ] System is production-ready

---

## If Any Item Fails

1. Check console for errors
2. Verify MongoDB is running
3. Check backend logs
4. Verify data exists in database
5. Clear browser cache
6. Restart servers
7. Re-run seed script if needed

---

**When all items are checked, your integration is complete! ✅🎉**
