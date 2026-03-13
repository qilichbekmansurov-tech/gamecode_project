from django.contrib import admin
from .models import Challenge, Submission, MiniGame, MiniGameScore, GameScore


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ['title', 'language', 'difficulty', 'xp_reward', 'total_submissions', 'is_active']
    list_filter = ['language', 'difficulty', 'is_active']
    search_fields = ['title', 'description']
    list_editable = ['is_active']


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ['student', 'challenge', 'status', 'score', 'tests_passed', 'tests_total', 'submitted_at']
    list_filter = ['status', 'submitted_at']
    search_fields = ['student__username', 'challenge__title']
    readonly_fields = ['submitted_at']


@admin.register(MiniGame)
class MiniGameAdmin(admin.ModelAdmin):
    list_display = ['title', 'game_type', 'difficulty', 'xp_reward', 'is_active']
    list_filter = ['game_type', 'is_active']


@admin.register(GameScore)
class GameScoreAdmin(admin.ModelAdmin):
    list_display = ['user', 'game_id', 'score', 'max_score', 'xp_earned', 'time_sec', 'played_at']
    list_filter  = ['game_id', 'played_at']
    search_fields= ['user__username']
    readonly_fields = ['played_at']
