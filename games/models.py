from django.db import models
from accounts.models import CustomUser

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='🎮')
    color = models.CharField(max_length=20, default='#6366f1')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Kategoriyalar'

class Game(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Oson'),
        ('medium', 'O\'rta'),
        ('hard', 'Qiyin'),
    ]
    LANGUAGE_CHOICES = [
        ('python', 'Python'),
        ('javascript', 'JavaScript'),
        ('html', 'HTML/CSS'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='games')
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='easy')
    language = models.CharField(max_length=20, choices=LANGUAGE_CHOICES, default='python')
    instructions = models.TextField()
    code_template = models.TextField(blank=True)
    solution = models.TextField()
    hints = models.TextField(blank=True, help_text='Har bir maslahat yangi qatordan')
    points_reward = models.IntegerField(default=10)
    time_limit = models.IntegerField(default=300, help_text='Soniyalarda')
    thumbnail = models.ImageField(upload_to='game_thumbnails/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    plays_count = models.IntegerField(default=0)

    def __str__(self):
        return self.title

    def get_hints_list(self):
        return [h.strip() for h in self.hints.split('\n') if h.strip()]

    class Meta:
        ordering = ['-created_at']

class GameSession(models.Model):
    STATUS_CHOICES = [
        ('in_progress', 'Davom etmoqda'),
        ('completed', 'Yakunlandi'),
        ('failed', 'Muvaffaqiyatsiz'),
    ]
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sessions')
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='sessions')
    submitted_code = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    score = models.IntegerField(default=0)
    attempts = models.IntegerField(default=0)
    time_spent = models.IntegerField(default=0, help_text='Soniyalarda')
    ai_feedback = models.TextField(blank=True)
    errors_log = models.TextField(blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']

class Leaderboard(models.Model):
    student = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    total_points = models.IntegerField(default=0)
    games_completed = models.IntegerField(default=0)
    rank = models.IntegerField(default=0)

    class Meta:
        ordering = ['-total_points']
