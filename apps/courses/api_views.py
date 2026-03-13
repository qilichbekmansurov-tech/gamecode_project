from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from .models import Course
from .serializers import CourseSerializer


class CourseListAPIView(ListAPIView):
    queryset = Course.objects.filter(is_published=True).select_related('teacher')
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]


class CourseDetailAPIView(RetrieveAPIView):
    queryset = Course.objects.filter(is_published=True)
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
