from rest_framework import serializers
from .models import School, Major, Year, Course, Teacher, Student


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['id', 'year', 'name', 'code', 'description', 'credits', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class TeacherSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    courses = CourseSerializer(many=True, read_only=True)
    course_ids = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(),
        many=True,
        write_only=True,
        source='courses',
        required=False
    )

    class Meta:
        model = Teacher
        fields = [
            'id', 'school', 'first_name', 'last_name', 'full_name',
            'email', 'phone', 'specialization', 'courses', 'course_ids',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class StudentSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    courses = CourseSerializer(many=True, read_only=True)
    course_ids = serializers.PrimaryKeyRelatedField(
        queryset=Course.objects.all(),
        many=True,
        write_only=True,
        source='courses',
        required=False
    )

    class Meta:
        model = Student
        fields = [
            'id', 'year', 'student_id', 'first_name', 'last_name', 'full_name',
            'email', 'phone', 'courses', 'course_ids', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class YearSerializer(serializers.ModelSerializer):
    courses = CourseSerializer(many=True, read_only=True)
    students_count = serializers.SerializerMethodField()

    class Meta:
        model = Year
        fields = ['id', 'major', 'year_number', 'name', 'courses', 'students_count', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

    def get_students_count(self, obj):
        return obj.students.count()


class MajorSerializer(serializers.ModelSerializer):
    years = YearSerializer(many=True, read_only=True)

    class Meta:
        model = Major
        fields = ['id', 'school', 'name', 'code', 'description', 'years', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class SchoolSerializer(serializers.ModelSerializer):
    majors = MajorSerializer(many=True, read_only=True)
    teachers_count = serializers.SerializerMethodField()

    class Meta:
        model = School
        fields = ['id', 'name', 'location', 'phone', 'email', 'majors', 'teachers_count', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

    def get_teachers_count(self, obj):
        return obj.teachers.count()


# Simplified serializers for list views (less nested data)
class SchoolListSerializer(serializers.ModelSerializer):
    majors_count = serializers.SerializerMethodField()
    teachers_count = serializers.SerializerMethodField()

    class Meta:
        model = School
        fields = ['id', 'name', 'location', 'phone', 'email', 'majors_count', 'teachers_count', 'created_at']

    def get_majors_count(self, obj):
        return obj.majors.count()

    def get_teachers_count(self, obj):
        return obj.teachers.count()


class MajorListSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source='school.name', read_only=True)
    years_count = serializers.SerializerMethodField()

    class Meta:
        model = Major
        fields = ['id', 'school', 'school_name', 'name', 'code', 'description', 'years_count', 'created_at']

    def get_years_count(self, obj):
        return obj.years.count()


class YearListSerializer(serializers.ModelSerializer):
    major_name = serializers.CharField(source='major.name', read_only=True)
    courses_count = serializers.SerializerMethodField()
    students_count = serializers.SerializerMethodField()

    class Meta:
        model = Year
        fields = ['id', 'major', 'major_name', 'year_number', 'name', 'courses_count', 'students_count', 'created_at']

    def get_courses_count(self, obj):
        return obj.courses.count()

    def get_students_count(self, obj):
        return obj.students.count()


class CourseListSerializer(serializers.ModelSerializer):
    year_name = serializers.CharField(source='year.name', read_only=True)
    teachers_count = serializers.SerializerMethodField()
    students_count = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ['id', 'year', 'year_name', 'name', 'code', 'description', 'credits', 'teachers_count', 'students_count', 'created_at']

    def get_teachers_count(self, obj):
        return obj.teachers.count()

    def get_students_count(self, obj):
        return obj.students.count()


class TeacherListSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    school_name = serializers.CharField(source='school.name', read_only=True)
    courses_count = serializers.SerializerMethodField()

    class Meta:
        model = Teacher
        fields = ['id', 'school', 'school_name', 'first_name', 'last_name', 'full_name', 'email', 'specialization', 'courses_count', 'created_at']

    def get_courses_count(self, obj):
        return obj.courses.count()


class StudentListSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    year_name = serializers.CharField(source='year.name', read_only=True)
    courses_count = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = ['id', 'year', 'year_name', 'student_id', 'first_name', 'last_name', 'full_name', 'email', 'courses_count', 'created_at']

    def get_courses_count(self, obj):
        return obj.courses.count()
