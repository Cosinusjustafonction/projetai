"""
URL configuration for school_management project.
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from schools.views import (
    SchoolViewSet, MajorViewSet, YearViewSet,
    CourseViewSet, TeacherViewSet, StudentViewSet
)

router = DefaultRouter()
router.register(r'schools', SchoolViewSet, basename='school')
router.register(r'majors', MajorViewSet, basename='major')
router.register(r'years', YearViewSet, basename='year')
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'teachers', TeacherViewSet, basename='teacher')
router.register(r'students', StudentViewSet, basename='student')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
]
