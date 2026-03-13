from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, XPLog


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role', 'level', 'xp', 'streak_days', 'is_active']
    list_filter = ['role', 'level', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-xp']
    fieldsets = UserAdmin.fieldsets + (
        ('GameCode', {'fields': ('role', 'avatar', 'bio', 'xp', 'level', 'streak_days')}),
    )


@admin.register(XPLog)
class XPLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount', 'reason', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'reason']
    readonly_fields = ['created_at']
