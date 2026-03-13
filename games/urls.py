from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    
    # Student
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('games/', views.game_list, name='game_list'),
    path('games/<int:game_id>/play/', views.play_game, name='play_game'),
    path('games/<int:game_id>/submit/', views.submit_code, name='submit_code'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
    
    # Admin
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/games/', views.admin_game_list, name='admin_game_list'),
    path('admin-panel/games/add/', views.add_game, name='add_game'),
    path('admin-panel/games/<int:game_id>/edit/', views.edit_game, name='edit_game'),
    path('admin-panel/games/<int:game_id>/delete/', views.delete_game, name='delete_game'),
    path('admin-panel/categories/', views.manage_categories, name='manage_categories'),
    path('admin-panel/students/', views.admin_students, name='admin_students'),
]
