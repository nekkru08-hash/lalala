from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404
from courses.models import StudyGroup, Enrollment
from courses.views import is_admin
from .models import Lesson, Assignment, Submission, Attendance, Announcement
from .forms import LessonForm, AssignmentForm, SubmissionForm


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
    announcements = group.announcements.order_by('-created_at')
    my_present = Attendance.objects.filter(lesson__group=group, student=request.user, present=True).count()

    return render(request, 'study/group_detail.html', {
        'group': group,
        'lessons': lessons,
        'students': students,
        'announcements': announcements,
        'my_present': my_present,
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

    assignments = lesson.assignments.all()
    students = group.enrollments.filter(status='studying').select_related('student')

    present_ids = []
    for attendance in lesson.attendances.filter(present=True):
        present_ids.append(attendance.student_id)

    return render(request, 'study/lesson_detail.html', {
        'lesson': lesson,
        'assignments': assignments,
        'students': students,
        'present_ids': present_ids,
        'is_teacher': teacher,
    })


@login_required
def assignment_create(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if not is_teacher_of(request.user, lesson.group):
        raise Http404

    if request.method == 'POST':
        form = AssignmentForm(request.POST)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.lesson = lesson
            assignment.save()
            return redirect('lesson-detail', lesson.pk)
    else:
        form = AssignmentForm()

    return render(request, 'form.html', {'form': form, 'title': f'Новое задание — {lesson.title}'})


@login_required
def assignment_detail(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    group = assignment.lesson.group

    if not can_see(request.user, group):
        raise Http404
    teacher = is_teacher_of(request.user, group)

    if teacher:
        submissions = assignment.submissions.select_related('student').order_by('-updated_at')
        return render(request, 'study/assignment_detail.html', {
            'assignment': assignment,
            'submissions': submissions,
            'is_teacher': True,
        })

    my_submission = assignment.submissions.filter(student=request.user).first()
    can_submit = my_submission is None or my_submission.status == 'returned'

    return render(request, 'study/assignment_detail.html', {
        'assignment': assignment,
        'my_submission': my_submission,
        'can_submit': can_submit,
        'form': SubmissionForm(),
        'is_teacher': False,
    })


@login_required
def submit(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if not is_student_of(request.user, assignment.lesson.group):
        raise Http404

    if request.method != 'POST':
        return redirect('assignment-detail', assignment.pk)

    my_submission = assignment.submissions.filter(student=request.user).first()

    if my_submission and my_submission.status != 'returned':
        return redirect('assignment-detail', assignment.pk)

    form = SubmissionForm(request.POST, request.FILES, instance=my_submission)
    if form.is_valid():
        submission = form.save(commit=False)
        submission.assignment = assignment
        submission.student = request.user
        submission.status = 'sent'
        submission.save()
        return redirect('assignment-detail', assignment.pk)

    return render(request, 'study/assignment_detail.html', {
        'assignment': assignment,
        'my_submission': my_submission,
        'can_submit': True,
        'form': form,
        'is_teacher': False,
    })


@login_required
def grade(request, pk):
    submission = get_object_or_404(Submission, pk=pk, status='sent')
    assignment = submission.assignment
    if not is_teacher_of(request.user, assignment.lesson.group):
        raise Http404

    if request.method != 'POST':
        return redirect('assignment-detail', assignment.pk)

    action = request.POST.get('action')
    score = request.POST.get('score', '')
    submission.comment = request.POST.get('comment', '')

    if action == 'return':
        submission.status = 'returned'
        submission.save()
        return redirect('assignment-detail', assignment.pk)

    if not score.isdigit():
        return redirect('assignment-detail', assignment.pk)
    if int(score) > assignment.max_score:
        return redirect('assignment-detail', assignment.pk)

    submission.score = int(score)
    submission.status = 'accepted'
    submission.save()
    return redirect('assignment-detail', assignment.pk)


@login_required
def attendance_save(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if not is_teacher_of(request.user, lesson.group):
        raise Http404

    if request.method == 'POST':
        present_ids = request.POST.getlist('present')
        lesson.attendances.all().delete()

        for enrollment in lesson.group.enrollments.filter(status='studying'):
            present = str(enrollment.student.pk) in present_ids
            Attendance.objects.create(lesson=lesson, student=enrollment.student, present=present)

    return redirect('lesson-detail', lesson.pk)


@login_required
def announcement_create(request, pk):
    group = get_object_or_404(StudyGroup, pk=pk)
    if not is_teacher_of(request.user, group):
        raise Http404

    if request.method != 'POST':
        return redirect('group-detail', group.pk)

    text = request.POST.get('text', '')
    if text:
        Announcement.objects.create(group=group, text=text)

    return redirect('group-detail', group.pk)
