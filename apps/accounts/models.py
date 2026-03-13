from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.conf import settings


class User(AbstractUser):
    """Extended user model with gamification fields."""
    ROLE_STUDENT = 'student'
    ROLE_TEACHER = 'teacher'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [
        (ROLE_STUDENT, 'Student'),
        (ROLE_TEACHER, 'Teacher'),
        (ROLE_ADMIN, 'Admin'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STUDENT)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)
    xp = models.PositiveIntegerField(default=0, db_index=True)
    level = models.CharField(max_length=20, default='Bronze')
    streak_days = models.PositiveIntegerField(default=0)
    last_login_date = models.DateField(null=True, blank=True)
    total_lessons_completed = models.PositiveIntegerField(default=0)
    total_challenges_solved = models.PositiveIntegerField(default=0)
    total_quizzes_passed = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-xp']

    def __str__(self):
        return f"{self.username} ({self.level})"

    @property
    def is_student(self):
        return self.role == self.ROLE_STUDENT

    @property
    def is_teacher(self):
        return self.role in (self.ROLE_TEACHER, self.ROLE_ADMIN)

    @property
    def xp_to_next_level(self):
        thresholds = settings.LEVEL_THRESHOLDS
        levels = list(thresholds.keys())
        for i, lvl in enumerate(levels):
            low, high = thresholds[lvl]
            if low <= self.xp <= high:
                if i + 1 < len(levels):
                    next_low = thresholds[levels[i+1]][0]
                    return next_low - self.xp
        return 0

    @property
    def level_progress_percent(self):
        thresholds = settings.LEVEL_THRESHOLDS
        low, high = thresholds.get(self.level, (0, 499))
        if high == float('inf'):
            return 100
        span = high - low
        earned = self.xp - low
        return min(int((earned / span) * 100), 100) if span > 0 else 0

    def update_level(self):
        """Recalculate level based on current XP."""
        for lvl, (low, high) in settings.LEVEL_THRESHOLDS.items():
            if low <= self.xp <= high:
                if self.level != lvl:
                    self.level = lvl
                    return True
        return False

    def add_xp(self, amount, reason=''):
        """Add XP and update level."""
        self.xp += amount
        self.update_level()
        self.save(update_fields=['xp', 'level'])
        XPLog.objects.create(user=self, amount=amount, reason=reason)

    def update_streak(self):
        """Update daily login streak."""
        today = timezone.now().date()
        if self.last_login_date:
            diff = (today - self.last_login_date).days
            if diff == 1:
                self.streak_days += 1
            elif diff > 1:
                self.streak_days = 1
        else:
            self.streak_days = 1
        self.last_login_date = today
        self.save(update_fields=['streak_days', 'last_login_date'])
        return self.streak_days

    def get_avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return '/static/images/default_avatar.png'


class XPLog(models.Model):
    """Log every XP transaction."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='xp_logs')
    amount = models.IntegerField()
    reason = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: +{self.amount} XP ({self.reason})"
