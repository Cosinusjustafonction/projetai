from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import School, Major, Year, Course, Teacher, Student
from .serializers import (
    SchoolSerializer, SchoolListSerializer,
    MajorSerializer, MajorListSerializer,
    YearSerializer, YearListSerializer,
    CourseSerializer, CourseListSerializer,
    TeacherSerializer, TeacherListSerializer,
    StudentSerializer, StudentListSerializer,
)


class SchoolViewSet(viewsets.ModelViewSet):
    """
    ViewSet for School CRUD operations.
    
    Hierarchy: School (top level)
    """
    queryset = School.objects.all()

    def get_serializer_class(self):
        if self.action == 'list':
            return SchoolListSerializer
        return SchoolSerializer

    @action(detail=True, methods=['get'])
    def majors(self, request, pk=None):
        """Get all majors for a specific school"""
        school = self.get_object()
        majors = school.majors.all()
        serializer = MajorListSerializer(majors, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def teachers(self, request, pk=None):
        """Get all teachers for a specific school"""
        school = self.get_object()
        teachers = school.teachers.all()
        serializer = TeacherListSerializer(teachers, many=True)
        return Response(serializer.data)


class MajorViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Major CRUD operations.
    
    Hierarchy: School -> Major
    """
    queryset = Major.objects.select_related('school').all()

    def get_serializer_class(self):
        if self.action == 'list':
            return MajorListSerializer
        return MajorSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        school_id = self.request.query_params.get('school_id')
        if school_id:
            queryset = queryset.filter(school_id=school_id)
        return queryset

    @action(detail=True, methods=['get'])
    def years(self, request, pk=None):
        """Get all years for a specific major"""
        major = self.get_object()
        years = major.years.all()
        serializer = YearListSerializer(years, many=True)
        return Response(serializer.data)


class YearViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Year CRUD operations.
    
    Hierarchy: School -> Major -> Year
    """
    queryset = Year.objects.select_related('major', 'major__school').all()

    def get_serializer_class(self):
        if self.action == 'list':
            return YearListSerializer
        return YearSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        major_id = self.request.query_params.get('major_id')
        school_id = self.request.query_params.get('school_id')
        if major_id:
            queryset = queryset.filter(major_id=major_id)
        if school_id:
            queryset = queryset.filter(major__school_id=school_id)
        return queryset

    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        """Get all courses for a specific year"""
        year = self.get_object()
        courses = year.courses.all()
        serializer = CourseListSerializer(courses, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        """Get all students for a specific year"""
        year = self.get_object()
        students = year.students.all()
        serializer = StudentListSerializer(students, many=True)
        return Response(serializer.data)


class CourseViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Course CRUD operations.
    
    Hierarchy: School -> Major -> Year -> Course
    """
    queryset = Course.objects.select_related(
        'year', 'year__major', 'year__major__school'
    ).all()

    def get_serializer_class(self):
        if self.action == 'list':
            return CourseListSerializer
        return CourseSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        year_id = self.request.query_params.get('year_id')
        major_id = self.request.query_params.get('major_id')
        school_id = self.request.query_params.get('school_id')
        if year_id:
            queryset = queryset.filter(year_id=year_id)
        if major_id:
            queryset = queryset.filter(year__major_id=major_id)
        if school_id:
            queryset = queryset.filter(year__major__school_id=school_id)
        return queryset

    @action(detail=True, methods=['get'])
    def teachers(self, request, pk=None):
        """Get all teachers for a specific course"""
        course = self.get_object()
        teachers = course.teachers.all()
        serializer = TeacherListSerializer(teachers, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        """Get all students enrolled in a specific course"""
        course = self.get_object()
        students = course.students.all()
        serializer = StudentListSerializer(students, many=True)
        return Response(serializer.data)


class TeacherViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Teacher CRUD operations.
    
    Hierarchy: School -> Teacher (can teach multiple courses)
    """
    queryset = Teacher.objects.select_related('school').prefetch_related('courses').all()

    def get_serializer_class(self):
        if self.action == 'list':
            return TeacherListSerializer
        return TeacherSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        school_id = self.request.query_params.get('school_id')
        if school_id:
            queryset = queryset.filter(school_id=school_id)
        return queryset

    @action(detail=True, methods=['post'])
    def assign_course(self, request, pk=None):
        """Assign a course to a teacher"""
        teacher = self.get_object()
        course_id = request.data.get('course_id')
        
        if not course_id:
            return Response(
                {'error': 'course_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            course = Course.objects.get(id=course_id)
            teacher.courses.add(course)
            return Response({'message': f'Course {course.name} assigned to {teacher.full_name}'})
        except Course.DoesNotExist:
            return Response(
                {'error': 'Course not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'])
    def remove_course(self, request, pk=None):
        """Remove a course from a teacher"""
        teacher = self.get_object()
        course_id = request.data.get('course_id')
        
        if not course_id:
            return Response(
                {'error': 'course_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            course = Course.objects.get(id=course_id)
            teacher.courses.remove(course)
            return Response({'message': f'Course {course.name} removed from {teacher.full_name}'})
        except Course.DoesNotExist:
            return Response(
                {'error': 'Course not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class StudentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Student CRUD operations.
    
    Hierarchy: School -> Major -> Year -> Student (can enroll in multiple courses)
    """
    queryset = Student.objects.select_related(
        'year', 'year__major', 'year__major__school'
    ).prefetch_related('courses').all()

    def get_serializer_class(self):
        if self.action == 'list':
            return StudentListSerializer
        return StudentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        year_id = self.request.query_params.get('year_id')
        major_id = self.request.query_params.get('major_id')
        school_id = self.request.query_params.get('school_id')
        if year_id:
            queryset = queryset.filter(year_id=year_id)
        if major_id:
            queryset = queryset.filter(year__major_id=major_id)
        if school_id:
            queryset = queryset.filter(year__major__school_id=school_id)
        return queryset

    @action(detail=True, methods=['post'])
    def enroll_course(self, request, pk=None):
        """Enroll a student in a course"""
        student = self.get_object()
        course_id = request.data.get('course_id')
        
        if not course_id:
            return Response(
                {'error': 'course_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            course = Course.objects.get(id=course_id)
            student.courses.add(course)
            return Response({'message': f'{student.full_name} enrolled in {course.name}'})
        except Course.DoesNotExist:
            return Response(
                {'error': 'Course not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'])
    def drop_course(self, request, pk=None):
        """Drop a course for a student"""
        student = self.get_object()
        course_id = request.data.get('course_id')
        
        if not course_id:
            return Response(
                {'error': 'course_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            course = Course.objects.get(id=course_id)
            student.courses.remove(course)
            return Response({'message': f'{student.full_name} dropped {course.name}'})
        except Course.DoesNotExist:
            return Response(
                {'error': 'Course not found'},
                status=status.HTTP_404_NOT_FOUND
            )
