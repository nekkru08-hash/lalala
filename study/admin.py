from django.contrib import admin
from .models import Lesson, Assignment, Submission, Attendance, Announcement


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'group', 'date']
    list_filter = ['group', 'date']


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'lesson', 'deadline', 'max_score']
    list_filter = ['deadline']


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ['assignment', 'student', 'status', 'score']
    list_filter = ['status']


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['lesson', 'student', 'present']
    list_filter = ['present']


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['group', 'text', 'created_at']
    list_filter = ['group']
