from django.urls import path
from . import views

urlpatterns = [
    path('', views.ChallengeListView.as_view(), name='challenge_list'),
    path('<int:pk>/', views.challenge_detail, name='challenge_detail'),
    path('<int:pk>/submit/', views.submit_challenge, name='submit_challenge'),
    path('minigames/', views.minigame_list, name='minigame_list'),
    path('minigames/<int:pk>/', views.minigame_play, name='minigame_play'),
]
