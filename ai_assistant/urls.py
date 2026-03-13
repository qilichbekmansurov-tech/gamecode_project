from django.urls import path
from . import views

urlpatterns = [
    path('chat/', views.ai_chat, name='ai_chat'),
    path('analyze/', views.ai_analyze_code, name='ai_analyze_code'),
    path('message/', views.ai_chat_message, name='ai_chat_message'),
    path('hint/', views.ai_hint, name='ai_hint'),
]
