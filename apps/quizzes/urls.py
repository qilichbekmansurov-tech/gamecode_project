from django.urls import path
from . import views

urlpatterns = [
    path('<int:pk>/', views.quiz_start, name='quiz_start'),
    path('<int:pk>/submit/', views.quiz_submit, name='quiz_submit'),
]
