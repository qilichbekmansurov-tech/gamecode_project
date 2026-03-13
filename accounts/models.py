from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('student', 'Talaba'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    full_name = models.CharField(max_length=200, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)
    points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def is_admin_user(self):
        return self.role == 'admin'

    def is_student(self):
        return self.role == 'student'

    def get_level_title(self):
        titles = {1: 'Yangi boshlovchi', 2: 'O\'rganuvchi', 3: 'Amaliyotchi', 4: 'Dasturchi', 5: 'Usta'}
        return titles.get(self.level, 'Usta')
