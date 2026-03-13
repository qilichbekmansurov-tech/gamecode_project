from django.db import models
from django.conf import settings


class Badge(models.Model):
    CATEGORY_CHOICES = [
        ('learning', 'Learning'),
        ('streak', 'Streak'),
        ('challenge', 'Challenge'),
        ('quiz', 'Quiz'),
        ('special', 'Special'),
    ]
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, default='bi-award')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='learning')
    color = models.CharField(max_length=20, default='gold')
    condition_key = models.CharField(max_length=100, help_text='e.g. lessons_completed')
    condition_value = models.PositiveIntegerField(default=1)
    xp_reward = models.PositiveIntegerField(default=150)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['category', 'condition_value']

    def __str__(self):
        return self.name


class UserBadge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'badge']
        ordering = ['-earned_at']

    def __str__(self):
        return f"{self.user.username} earned {self.badge.name}"
