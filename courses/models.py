from django.db import models
from django.conf import settings
from django.db.models import Sum


class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    program = models.TextField()
    image = models.ImageField(upload_to='courses/', blank=True)
    price = models.PositiveIntegerField()
    months = models.PositiveSmallIntegerField()
    is_open = models.BooleanField(default=True)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def full_price(self):
        return self.months * self.price


class StudyGroup(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='groups')
    name = models.CharField(max_length=30, unique=True)
    image = models.ImageField(upload_to='groups/', blank=True)
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='teaching_groups', limit_choices_to={'role': 'teacher'})
    days = models.CharField(max_length=50)
    time = models.TimeField()
    room = models.CharField(max_length=20)
    start_date = models.DateField()
    end_date = models.DateField()
    max_students = models.PositiveSmallIntegerField()

    def __str__(self):
        return self.name

    def students_count(self):
        return self.enrollments.filter(status='studying').count()

    def places_left(self):
        return self.max_students - self.students_count()
