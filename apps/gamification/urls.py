from django.urls import path
from . import views

urlpatterns = [
    path('badges/', views.badges_view, name='badges'),
]
