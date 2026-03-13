from rest_framework import serializers
from .models import Course, Lesson, CourseEnrollment


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'slug', 'order', 'xp_reward', 'is_free']


class CourseSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)
    total_lessons = serializers.ReadOnlyField()
    total_students = serializers.ReadOnlyField()
    teacher_name = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ['id', 'title', 'slug', 'description', 'language', 'difficulty',
                  'teacher_name', 'total_lessons', 'total_students', 'lessons', 'created_at']

    def get_teacher_name(self, obj):
        return obj.teacher.get_full_name() if obj.teacher else ''


class EnrollmentSerializer(serializers.ModelSerializer):
    course_title = serializers.ReadOnlyField(source='course.title')

    class Meta:
        model = CourseEnrollment
        fields = ['id', 'course', 'course_title', 'enrolled_at', 'progress_percent', 'completed']
