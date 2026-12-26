from django.urls import path
from . import views

urlpatterns = [
    path('my-groups/', views.my_groups, name='my-groups'),
    path('group/<int:pk>/', views.group_detail, name='group-detail'),
    path('lesson-create/<int:pk>/', views.lesson_create, name='lesson-create'),
    path('lesson/<int:pk>/', views.lesson_detail, name='lesson-detail'),
    path('assignment-create/<int:pk>/', views.assignment_create, name='assignment-create'),
    path('assignment/<int:pk>/', views.assignment_detail, name='assignment-detail'),
    path('submit/<int:pk>/', views.submit, name='submit'),
    path('grade/<int:pk>/', views.grade, name='grade'),
    path('attendance/<int:pk>/', views.attendance_save, name='attendance-save'),
    path('announcement-create/<int:pk>/', views.announcement_create, name='announcement-create'),
]
