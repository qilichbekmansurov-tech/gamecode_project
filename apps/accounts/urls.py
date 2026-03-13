from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('',                    views.dashboard_view,     name='home'),
    path('dashboard/',          views.dashboard_view,     name='dashboard'),
    path('accounts/register/',  views.register_view,      name='register'),
    path('accounts/login/',     views.login_view,         name='login'),
    path('accounts/logout/',    views.logout_view,        name='logout'),
    path('profile/',            views.profile_view,       name='profile'),
    path('profile/edit/',       views.profile_edit_view,  name='profile_edit'),
    path('profile/<str:username>/', views.profile_view,   name='profile_detail'),
    path('leaderboard/',        views.LeaderboardView.as_view(), name='leaderboard'),

    # AI Chat
    path('ai-chat/',            views.ai_chat_view,       name='ai_chat'),

    # APIs
    path('api/ai-chat/',        views.ai_chat_api,        name='ai_chat_api'),
    path('api/stats/',          views.stats_api,          name='stats_api'),
]
