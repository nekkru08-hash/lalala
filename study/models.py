from django.db import models
from django.conf import settings
from courses.models import StudyGroup


class Lesson(models.Model):
    group = models.ForeignKey(StudyGroup, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    date = models.DateField()
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='lessons/', blank=True)
    link = models.URLField(blank=True)

    def __str__(self):
        return self.title


class Assignment(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    text = models.TextField()
    deadline = models.DateField()
    max_score = models.PositiveSmallIntegerField()

    def __str__(self):
        return self.title


class Submission(models.Model):
    STATUS_CHOICES = [
        ('sent', 'На проверке'),
        ('accepted', 'Принято'),
        ('returned', 'На доработку'),
    ]
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submissions')
    text = models.TextField(blank=True)
    file = models.FileField(upload_to='submissions/', blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='sent')
    score = models.PositiveSmallIntegerField(null=True, blank=True)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.student.username} — {self.assignment.title}'

    def is_late(self):
        return self.updated_at.date() > self.assignment.deadline


class Attendance(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='attendances')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attendances')
    present = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.student.username} — {self.lesson.title}'


class Announcement(models.Model):
    group = models.ForeignKey(StudyGroup, on_delete=models.CASCADE, related_name='announcements')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.text[:30]
