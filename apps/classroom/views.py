import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.contrib import messages
from .models import Classroom
from apps.accounts.models import User
from apps.courses.models import CourseEnrollment, LessonCompletion


@login_required
def classroom_list(request):
    if request.user.is_teacher:
        classrooms = Classroom.objects.filter(teacher=request.user)
    else:
        classrooms = request.user.joined_classrooms.all()
    return render(request, 'classroom/list.html', {'classrooms': classrooms})


@login_required
def classroom_create(request):
    if not request.user.is_teacher:
        messages.error(request, 'Only teachers can create classrooms.')
        return redirect('classroom_list')
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            cls = Classroom.objects.create(name=name, teacher=request.user)
            messages.success(request, f'Classroom "{name}" created! Code: {cls.invite_code}')
            return redirect('classroom_detail', pk=cls.pk)
    return render(request, 'classroom/create.html')


@login_required
def classroom_detail(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)
    if not (classroom.teacher == request.user or
            request.user in classroom.students.all()):
        messages.error(request, 'Access denied.')
        return redirect('classroom_list')
    students = classroom.students.all().order_by('-xp')
    return render(request, 'classroom/detail.html', {
        'classroom': classroom,
        'students': students,
    })


@login_required
def join_classroom(request):
    if request.method == 'POST':
        code = request.POST.get('code', '').strip().upper()
        try:
            cls = Classroom.objects.get(invite_code=code)
            cls.students.add(request.user)
            messages.success(request, f'Joined "{cls.name}"!')
            return redirect('classroom_detail', pk=cls.pk)
        except Classroom.DoesNotExist:
            messages.error(request, 'Invalid invite code.')
    return render(request, 'classroom/join.html')


@login_required
def export_results(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk, teacher=request.user)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{classroom.name}_results.csv"'
    writer = csv.writer(response)
    writer.writerow(['Username', 'Name', 'XP', 'Level', 'Streak', 'Lessons', 'Challenges', 'Quizzes'])
    for s in classroom.students.all().order_by('-xp'):
        writer.writerow([
            s.username, s.get_full_name(), s.xp, s.level,
            s.streak_days, s.total_lessons_completed,
            s.total_challenges_solved, s.total_quizzes_passed
        ])
    return response
