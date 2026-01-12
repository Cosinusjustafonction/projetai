from django.contrib import admin
from .models import School, Major, Year, Course, Teacher, Student


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'email', 'created_at']
    search_fields = ['name', 'location', 'email']


@admin.register(Major)
class MajorAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'school', 'created_at']
    list_filter = ['school']
    search_fields = ['name', 'code']


@admin.register(Year)
class YearAdmin(admin.ModelAdmin):
    list_display = ['name', 'year_number', 'major', 'created_at']
    list_filter = ['major__school', 'major', 'year_number']
    search_fields = ['name']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'year', 'credits', 'created_at']
    list_filter = ['year__major__school', 'year__major', 'year']
    search_fields = ['name', 'code']


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'school', 'specialization', 'created_at']
    list_filter = ['school', 'specialization']
    search_fields = ['first_name', 'last_name', 'email']
    filter_horizontal = ['courses']


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'student_id', 'email', 'year', 'created_at']
    list_filter = ['year__major__school', 'year__major', 'year']
    search_fields = ['first_name', 'last_name', 'student_id', 'email']
    filter_horizontal = ['courses']
