from django.db import models


class School(models.Model):
    """
    Top-level entity in the hierarchy.
    School -> Majors -> Years -> Courses
    School -> Teachers
    """
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=300)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Major(models.Model):
    """
    Belongs to a School.
    Contains Years.
    """
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name='majors'
    )
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ['school', 'code']

    def __str__(self):
        return f"{self.name} ({self.code})"


class Year(models.Model):
    """
    Belongs to a Major.
    Contains Courses and Students.
    """
    YEAR_CHOICES = [
        (1, 'First Year'),
        (2, 'Second Year'),
        (3, 'Third Year'),
        (4, 'Fourth Year'),
        (5, 'Fifth Year'),
    ]

    major = models.ForeignKey(
        Major,
        on_delete=models.CASCADE,
        related_name='years'
    )
    year_number = models.IntegerField(choices=YEAR_CHOICES)
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['year_number']
        unique_together = ['major', 'year_number']

    def __str__(self):
        return f"{self.major.name} - {self.name}"


class Course(models.Model):
    """
    Belongs to a Year.
    Can be taught by multiple Teachers.
    Can have multiple Students enrolled.
    """
    year = models.ForeignKey(
        Year,
        on_delete=models.CASCADE,
        related_name='courses'
    )
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    credits = models.IntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class Teacher(models.Model):
    """
    Belongs to a School.
    Can teach multiple Courses.
    """
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name='teachers'
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    specialization = models.CharField(max_length=200)
    courses = models.ManyToManyField(
        Course,
        related_name='teachers',
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Student(models.Model):
    """
    Belongs to a Year.
    Can be enrolled in multiple Courses.
    """
    year = models.ForeignKey(
        Year,
        on_delete=models.CASCADE,
        related_name='students'
    )
    student_id = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    courses = models.ManyToManyField(
        Course,
        related_name='students',
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.student_id})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
