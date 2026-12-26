from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404
from courses.models import StudyGroup, Enrollment
from courses.views import is_admin
from .models import Lesson
from .forms import LessonForm


def is_teacher_of(user, group):
    if is_admin(user):
        return True
    return group.teacher == user


def is_student_of(user, group):
    return Enrollment.objects.filter(student=user, group=group, status='studying').exists()


def can_see(user, group):
    if is_teacher_of(user, group):
        return True
    return is_student_of(user, group)


@login_required
def my_groups(request):
    if is_admin(request.user):
        groups = StudyGroup.objects.all()
    elif request.user.role == 'teacher':
        groups = request.user.teaching_groups.all()
    else:
        groups = StudyGroup.objects.filter(enrollments__student=request.user, enrollments__status='studying')

    groups = groups.select_related('course', 'teacher')
    return render(request, 'study/my_groups.html', {'groups': groups})


@login_required
def group_detail(request, pk):
    group = get_object_or_404(StudyGroup, pk=pk)

    if not can_see(request.user, group):
        raise Http404
    teacher = is_teacher_of(request.user, group)

    lessons = group.lessons.order_by('-date')
    students = group.enrollments.filter(status='studying').select_related('student')

    return render(request, 'study/group_detail.html', {
        'group': group,
        'lessons': lessons,
        'students': students,
        'is_teacher': teacher,
    })


@login_required
def lesson_create(request, pk):
    group = get_object_or_404(StudyGroup, pk=pk)
    if not is_teacher_of(request.user, group):
        raise Http404

    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.group = group
            lesson.save()
            return redirect('group-detail', group.pk)
    else:
        form = LessonForm()

    return render(request, 'form.html', {'form': form, 'title': f'Новое занятие — {group.name}'})


@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    group = lesson.group

    if not can_see(request.user, group):
        raise Http404
    teacher = is_teacher_of(request.user, group)

    return render(request, 'study/lesson_detail.html', {
        'lesson': lesson,
        'is_teacher': teacher,
    })
