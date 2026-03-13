from django.contrib import admin
from .models import Classroom


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ['name', 'teacher', 'invite_code', 'created_at']
    search_fields = ['name', 'teacher__username']
    filter_horizontal = ['students', 'courses']
