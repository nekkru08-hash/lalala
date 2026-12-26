from django.shortcuts import render, get_object_or_404
from django.db.models import Avg, Count
from .models import Course


def home(request):
    new_courses = Course.objects.filter(is_open=True).order_by('-created_at')[:6]
    popular_courses = Course.objects.order_by('-views')[:4]
    return render(request, 'course/home.html', {
        'new_courses': new_courses,
        'popular_courses': popular_courses,
    })


def course_list(request):
    courses = Course.objects.all()

    q = request.GET.get('q', '')
    price_max = request.GET.get('price_max', '')
    only_open = request.GET.get('only_open', '')
    sort = request.GET.get('sort', 'new')

    if q:
        courses = courses.filter(title__icontains=q)
    if price_max.isdigit():
        courses = courses.filter(price__lte=price_max)
    if only_open:
        courses = courses.filter(is_open=True)

    if sort == 'cheap':
        courses = courses.order_by('price')
    elif sort == 'expensive':
        courses = courses.order_by('-price')
    else:
        courses = courses.order_by('-created_at')

    stats = courses.aggregate(count=Count('id'), avg_price=Avg('price'))

    return render(request, 'course/course_list.html', {
        'courses': courses,
        'stats': stats,
        'q': q,
        'price_max': price_max,
        'only_open': only_open,
        'sort': sort,
    })


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)

    course.views += 1
    course.save()

    groups = course.groups.select_related('teacher')

    return render(request, 'course/course_detail.html', {
        'course': course,
        'groups': groups,
    })
