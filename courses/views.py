from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.db.models import Avg, Count
from .models import Course, StudyGroup, Enrollment
from .forms import CourseForm, GroupForm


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


def is_admin(user):
    if user.is_superuser:
        return True
    return user.role == 'admin'


@login_required
def course_create(request):
    if not is_admin(request.user):
        raise Http404

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save()
            return redirect('course-detail', course.pk)
    else:
        form = CourseForm()

    return render(request, 'form.html', {'form': form, 'title': 'Новый курс'})


@login_required
def course_update(request, pk):
    if not is_admin(request.user):
        raise Http404
    course = get_object_or_404(Course, pk=pk)

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            return redirect('course-detail', course.pk)
    else:
        form = CourseForm(instance=course)

    return render(request, 'form.html', {'form': form, 'title': 'Изменить курс'})


@login_required
def group_create(request):
    if not is_admin(request.user):
        raise Http404

    if request.method == 'POST':
        form = GroupForm(request.POST, request.FILES)
        if form.is_valid():
            group = form.save()
            return redirect('course-detail', group.course.pk)
    else:
        form = GroupForm()

    return render(request, 'form.html', {'form': form, 'title': 'Новая группа'})


@login_required
def enroll(request, pk):
    course = get_object_or_404(Course, pk=pk)

    if request.method != 'POST':
        return redirect('course-detail', course.pk)
    if request.user.role != 'student':
        return redirect('course-detail', course.pk)
    if not course.is_open:
        return redirect('course-detail', course.pk)

    already = Enrollment.objects.filter(student=request.user, course=course, status__in=['pending', 'studying']).exists()
    if already:
        return redirect('course-detail', course.pk)

    Enrollment.objects.create(student=request.user, course=course)
    return redirect('my-study')


@login_required
def my_study(request):
    enrollments = request.user.enrollments.select_related('course', 'group')
    return render(request, 'course/my_study.html', {'enrollments': enrollments})


@login_required
def enrollment_list(request):
    if not is_admin(request.user):
        raise Http404
    enrollments = Enrollment.objects.select_related('student', 'course', 'group').order_by('-created_at')
    return render(request, 'course/enrollment_list.html', {'enrollments': enrollments})


@login_required
def enrollment_approve(request, pk):
    if not is_admin(request.user):
        raise Http404

    enrollment = get_object_or_404(Enrollment, pk=pk, status='pending')

    groups = enrollment.course.groups.all()
    error = ''

    if request.method == 'POST':
        group_id = request.POST.get('group')
        group = get_object_or_404(StudyGroup, pk=group_id, course=enrollment.course)

        if group.places_left() <= 0:
            error = 'В этой группе нет свободных мест'
        else:
            enrollment.group = group
            enrollment.status = 'studying'
            enrollment.save()
            return redirect('enrollment-list')

    return render(request, 'course/enrollment_approve.html', {
        'enrollment': enrollment,
        'groups': groups,
        'error': error,
    })


@login_required
def enrollment_reject(request, pk):
    if not is_admin(request.user):
        raise Http404

    enrollment = get_object_or_404(Enrollment, pk=pk, status__in=['pending', 'studying'])

    if request.method == 'POST':
        enrollment.status = 'cancelled'
        enrollment.save()

    return redirect('enrollment-list')


def stats(request):
    courses_count = Course.objects.count()
    groups_count = StudyGroup.objects.count()
    pending_count = Enrollment.objects.filter(status='pending').count()
    studying_count = Enrollment.objects.filter(status='studying').count()
    avg_price = Course.objects.aggregate(avg=Avg('price'))['avg']
    top_courses = Course.objects.annotate(total=Count('enrollments')).order_by('-total')[:5]

    return render(request, 'course/stats.html', {
        'courses_count': courses_count,
        'groups_count': groups_count,
        'pending_count': pending_count,
        'studying_count': studying_count,
        'avg_price': avg_price,
        'top_courses': top_courses,
    })
