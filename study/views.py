from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404
from courses.models import StudyGroup
from courses.views import is_admin
from .models import Lesson, Assignment, Submission, Attendance
from .forms import LessonForm, AssignmentForm, SubmissionForm


def is_teacher_of(user, group):
    return is_admin(user) or group.teacher == user


def is_student_of(user, group):
    return group.enrollments.filter(student=user, status='studying').exists()


def check_teacher(user, group):
    if not is_teacher_of(user, group):
        raise Http404


def check_member(user, group):
    if not is_teacher_of(user, group) and not is_student_of(user, group):
        raise Http404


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
    check_member(request.user, group)

    return render(request, 'study/group_detail.html', {
        'group': group,
        'lessons': group.lessons.order_by('-date'),
        'students': group.enrollments.filter(status='studying').select_related('student'),
        'announcements': group.announcements.order_by('-created_at'),
        'my_present': Attendance.objects.filter(lesson__group=group, student=request.user, present=True).count(),
        'is_teacher': is_teacher_of(request.user, group),
    })


@login_required
def lesson_create(request, pk):
    group = get_object_or_404(StudyGroup, pk=pk)
    check_teacher(request.user, group)

    form = LessonForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.instance.group = group
        form.save()
        return redirect('group-detail', group.pk)

    return render(request, 'form.html', {'form': form, 'title': f'Новое занятие — {group.name}'})


@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    group = lesson.group
    check_member(request.user, group)

    return render(request, 'study/lesson_detail.html', {
        'lesson': lesson,
        'assignments': lesson.assignments.all(),
        'students': group.enrollments.filter(status='studying').select_related('student'),
        'present_ids': lesson.attendances.filter(present=True).values_list('student_id', flat=True),
        'is_teacher': is_teacher_of(request.user, group),
    })


@login_required
def assignment_create(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    check_teacher(request.user, lesson.group)

    form = AssignmentForm(request.POST or None)
    if form.is_valid():
        form.instance.lesson = lesson
        form.save()
        return redirect('lesson-detail', lesson.pk)

    return render(request, 'form.html', {'form': form, 'title': f'Новое задание — {lesson.title}'})


@login_required
def assignment_detail(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    group = assignment.lesson.group
    check_member(request.user, group)

    # преподаватель видит все работы
    if is_teacher_of(request.user, group):
        return render(request, 'study/assignment_detail.html', {
            'assignment': assignment,
            'submissions': assignment.submissions.select_related('student').order_by('-updated_at'),
            'is_teacher': True,
        })

    # студент видит свою работу и сдаёт её
    my_submission = assignment.submissions.filter(student=request.user).first()
    can_submit = my_submission is None or my_submission.status == 'returned'

    form = SubmissionForm(request.POST or None, request.FILES or None, instance=my_submission)
    if can_submit and form.is_valid():
        form.instance.assignment = assignment
        form.instance.student = request.user
        form.instance.status = 'sent'
        form.save()
        return redirect('assignment-detail', assignment.pk)

    return render(request, 'study/assignment_detail.html', {
        'assignment': assignment,
        'my_submission': my_submission,
        'can_submit': can_submit,
        'form': form,
        'is_teacher': False,
    })


@login_required
def grade(request, pk):
    submission = get_object_or_404(Submission, pk=pk, status='sent')
    assignment = submission.assignment
    check_teacher(request.user, assignment.lesson.group)

    if request.method == 'POST':
        score = request.POST.get('score', '')
        submission.comment = request.POST.get('comment', '')

        if request.POST.get('action') == 'return':
            submission.status = 'returned'
            submission.save()
        elif score.isdigit() and int(score) <= assignment.max_score:
            submission.score = int(score)
            submission.status = 'accepted'
            submission.save()

    return redirect('assignment-detail', assignment.pk)


@login_required
def attendance_save(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    check_teacher(request.user, lesson.group)

    if request.method == 'POST':
        present_ids = request.POST.getlist('present')
        lesson.attendances.all().delete()
        for e in lesson.group.enrollments.filter(status='studying'):
            lesson.attendances.create(student=e.student, present=str(e.student_id) in present_ids)

    return redirect('lesson-detail', lesson.pk)


@login_required
def announcement_create(request, pk):
    group = get_object_or_404(StudyGroup, pk=pk)
    check_teacher(request.user, group)

    text = request.POST.get('text')
    if text:
        group.announcements.create(text=text)

    return redirect('group-detail', group.pk)
