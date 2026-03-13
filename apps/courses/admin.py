from django.contrib import admin
from .models import Course, Lesson, Category, CourseEnrollment, LessonCompletion


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'color']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'language', 'difficulty', 'teacher', 'is_published', 'total_students']
    list_filter = ['language', 'difficulty', 'is_published']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_published']


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'order', 'xp_reward', 'is_free']
    list_filter = ['course', 'is_free']
    search_fields = ['title']
    prepopulated_fields = {'slug': ('title',)}


@admin.register(CourseEnrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'progress_percent', 'completed', 'enrolled_at']
    list_filter = ['completed', 'enrolled_at']


@admin.register(LessonCompletion)
class LessonCompletionAdmin(admin.ModelAdmin):
    list_display = ['user', 'lesson', 'completed_at']
