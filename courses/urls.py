from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('courses/', views.course_list, name='course-list'),
    path('course/<int:pk>/', views.course_detail, name='course-detail'),
    path('course-create/', views.course_create, name='course-create'),
    path('course-update/<int:pk>/', views.course_update, name='course-update'),
    path('group-create/', views.group_create, name='group-create'),
    path('enroll/<int:pk>/', views.enroll, name='enroll'),
    path('my-study/', views.my_study, name='my-study'),
    path('enrollments/', views.enrollment_list, name='enrollment-list'),
    path('enrollment-approve/<int:pk>/', views.enrollment_approve, name='enrollment-approve'),
    path('enrollment-reject/<int:pk>/', views.enrollment_reject, name='enrollment-reject'),
    path('stats/', views.stats, name='stats'),
]
