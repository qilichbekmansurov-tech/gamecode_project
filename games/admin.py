from django.contrib import admin
from .models import Game, Category, GameSession

@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'difficulty', 'language', 'points_reward', 'is_active', 'plays_count']
    list_filter = ['difficulty', 'language', 'category', 'is_active']
    search_fields = ['title', 'description']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon']

@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ['student', 'game', 'status', 'score', 'attempts']
    list_filter = ['status']
