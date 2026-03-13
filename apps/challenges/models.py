from django.db import models
from django.conf import settings
import json


class Challenge(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    LANG_CHOICES = [
        ('python', 'Python'),
        ('javascript', 'JavaScript'),
        ('java', 'Java'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    language = models.CharField(max_length=20, choices=LANG_CHOICES, default='python')
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='easy')
    starter_code = models.TextField(default='# Write your solution here\n')
    solution_code = models.TextField(blank=True)
    test_cases = models.JSONField(default=list)
    xp_reward = models.PositiveIntegerField(default=100)
    hints = models.TextField(blank=True)
    lesson = models.ForeignKey('courses.Lesson', on_delete=models.SET_NULL,
                                null=True, blank=True, related_name='challenges')
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'difficulty']

    def __str__(self):
        return f"[{self.get_difficulty_display()}] {self.title}"

    @property
    def total_submissions(self):
        return self.submissions.count()

    @property
    def success_rate(self):
        total = self.total_submissions
        if total == 0:
            return 0
        passed = self.submissions.filter(passed=True).count()
        return int((passed / total) * 100)


class Submission(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('passed', 'Passed'),
        ('failed', 'Failed'),
        ('error', 'Error'),
    ]

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 related_name='submissions')
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name='submissions')
    code = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    passed = models.BooleanField(default=False)
    score = models.FloatField(default=0.0)
    output = models.TextField(blank=True)
    error_message = models.TextField(blank=True)
    tests_passed = models.PositiveIntegerField(default=0)
    tests_total = models.PositiveIntegerField(default=0)
    execution_time = models.FloatField(default=0.0)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.student.username} -> {self.challenge.title} ({self.status})"


class MiniGame(models.Model):
    GAME_TYPES = [
        ('puzzle', 'Code Puzzle'),
        ('debug', 'Debug Challenge'),
        ('typing', 'Speed Typing'),
    ]

    title = models.CharField(max_length=200)
    game_type = models.CharField(max_length=20, choices=GAME_TYPES)
    description = models.TextField()
    content = models.JSONField(default=dict)
    difficulty = models.CharField(max_length=10, default='easy')
    xp_reward = models.PositiveIntegerField(default=50)
    time_limit = models.PositiveIntegerField(default=60)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"[{self.get_game_type_display()}] {self.title}"


class MiniGameScore(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='minigame_scores')
    game = models.ForeignKey(MiniGame, on_delete=models.CASCADE, related_name='scores')
    score = models.PositiveIntegerField(default=0)
    time_taken = models.FloatField(default=0.0)
    completed = models.BooleanField(default=False)
    played_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-score', 'time_taken']

    def __str__(self):
        return f"{self.user.username} - {self.game.title}: {self.score}"


class GameScore(models.Model):
    """Har bir o'yin uchun natijalarni saqlash."""
    GAME_CHOICES = [
        ('puzzle',   'Kod Yig\'uvchi'),
        ('memory',   'Xotira Kartalar'),
        ('bugfinder','Bug Ovchi'),
        ('loop',     'Loop Simulyator'),
        ('js',       'JS Maydoni'),
        ('html',     'Veb-sahifa Qur'),
        ('calculator','Kalkulyator Qur'),
        ('python',   'Python Viktorina'),
        ('blocks',   'Kod Bloklari'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='game_scores'
    )
    game_id   = models.CharField(max_length=30, choices=GAME_CHOICES, db_index=True)
    score     = models.PositiveIntegerField(default=0)
    max_score = models.PositiveIntegerField(default=0)
    time_sec  = models.FloatField(default=0.0)   # yakunlash vaqti (soniyada)
    xp_earned = models.PositiveIntegerField(default=0)
    played_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-score', 'time_sec']
        indexes = [
            models.Index(fields=['game_id', '-score']),
            models.Index(fields=['user', 'game_id']),
        ]

    def __str__(self):
        return f"{self.user.username} | {self.game_id} | {self.score} ball"

    @classmethod
    def get_leaderboard(cls, game_id, limit=10):
        """O'yin bo'yicha eng yaxshi 10 natija."""
        from django.db.models import Max
        top = (
            cls.objects
            .filter(game_id=game_id)
            .values('user__username', 'user__level')
            .annotate(best=Max('score'))
            .order_by('-best')[:limit]
        )
        return list(top)

    @classmethod
    def get_personal_best(cls, user, game_id):
        """Foydalanuvchining shaxsiy rekordi."""
        qs = cls.objects.filter(user=user, game_id=game_id)
        return qs.order_by('-score').first()
