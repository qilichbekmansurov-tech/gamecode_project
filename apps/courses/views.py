from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Course, Lesson, CourseEnrollment, LessonCompletion


class CourseListView(LoginRequiredMixin, ListView):
    model = Course
    template_name = 'courses/course_list.html'
    context_object_name = 'courses'

    def get_queryset(self):
        qs = Course.objects.filter(is_published=True).select_related('teacher', 'category')
        lang = self.request.GET.get('lang')
        diff = self.request.GET.get('difficulty')
        if lang:
            qs = qs.filter(language=lang)
        if diff:
            qs = qs.filter(difficulty=diff)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        enrolled_ids = CourseEnrollment.objects.filter(
            user=user).values_list('course_id', flat=True)
        ctx['enrolled_ids'] = set(enrolled_ids)
        ctx['lang_choices'] = Course.LANG_CHOICES
        ctx['diff_choices'] = Course.DIFFICULTY_CHOICES
        return ctx


@login_required
def course_detail_view(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    lessons = course.lessons.all()
    enrollment = CourseEnrollment.objects.filter(
        user=request.user, course=course).first()
    completed_ids = set()
    if enrollment:
        completed_ids = set(LessonCompletion.objects.filter(
            user=request.user, lesson__course=course).values_list('lesson_id', flat=True))
    context = {
        'course': course,
        'lessons': lessons,
        'enrollment': enrollment,
        'completed_ids': completed_ids,
    }
    return render(request, 'courses/course_detail.html', context)


@login_required
def enroll_course(request, slug):
    course = get_object_or_404(Course, slug=slug)
    enrollment, created = CourseEnrollment.objects.get_or_create(
        user=request.user, course=course)
    if created:
        messages.success(request, f'Enrolled in {course.title}!')
    return redirect('course_detail', slug=slug)


@login_required
def lesson_detail_view(request, course_slug, lesson_slug):
    course = get_object_or_404(Course, slug=course_slug)
    lesson = get_object_or_404(Lesson, slug=lesson_slug, course=course)
    enrollment = get_object_or_404(CourseEnrollment, user=request.user, course=course)

    is_completed = LessonCompletion.objects.filter(
        user=request.user, lesson=lesson).exists()

    lessons = list(course.lessons.all())
    lesson_idx = next((i for i, l in enumerate(lessons) if l.id == lesson.id), 0)
    prev_lesson = lessons[lesson_idx - 1] if lesson_idx > 0 else None
    next_lesson = lessons[lesson_idx + 1] if lesson_idx < len(lessons) - 1 else None

    from apps.quizzes.models import Quiz
    quiz = Quiz.objects.filter(lesson=lesson).first()

    context = {
        'course': course,
        'lesson': lesson,
        'is_completed': is_completed,
        'prev_lesson': prev_lesson,
        'next_lesson': next_lesson,
        'quiz': quiz,
    }
    return render(request, 'courses/lesson_detail.html', context)


@login_required
def complete_lesson(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    enrollment = get_object_or_404(
        CourseEnrollment, user=request.user, course=lesson.course)

    completion, created = LessonCompletion.objects.get_or_create(
        user=request.user, lesson=lesson)
    if created:
        request.user.add_xp(settings.XP_COMPLETE_LESSON, f'Completed lesson: {lesson.title}')
        request.user.total_lessons_completed += 1
        request.user.save(update_fields=['total_lessons_completed'])
        enrollment.update_progress()
        messages.success(request, f'+{settings.XP_COMPLETE_LESSON} XP! Lesson completed!')

        from apps.gamification.utils import check_and_award_badges
        check_and_award_badges(request.user)

    return redirect('lesson_detail', course_slug=lesson.course.slug, lesson_slug=lesson.slug)
