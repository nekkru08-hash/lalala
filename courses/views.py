from django.shortcuts import render, get_object_or_404
from .models import Course


def home(request):
    new_courses = Course.objects.filter(is_open=True).order_by('-created_at')[:6]
    popular_courses = Course.objects.order_by('-views')[:4]
    return render(request, 'course/home.html', {
        'new_courses': new_courses,
        'popular_courses': popular_courses,
    })


def course_list(request):
    courses = Course.objects.order_by('-created_at')
    return render(request, 'course/course_list.html', {'courses': courses})


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)

    course.views += 1
    course.save()

    groups = course.groups.select_related('teacher')

    return render(request, 'course/course_detail.html', {
        'course': course,
        'groups': groups,
    })
