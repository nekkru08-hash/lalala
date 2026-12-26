from django.urls import path
from . import views

urlpatterns = [
    path('my-groups/', views.my_groups, name='my-groups'),
    path('group/<int:pk>/', views.group_detail, name='group-detail'),
    path('lesson-create/<int:pk>/', views.lesson_create, name='lesson-create'),
    path('lesson/<int:pk>/', views.lesson_detail, name='lesson-detail'),
]
