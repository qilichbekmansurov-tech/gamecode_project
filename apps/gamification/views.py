from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from .models import Badge, UserBadge
from apps.accounts.models import User


@login_required
def badges_view(request):
    all_badges = Badge.objects.filter(is_active=True)
    earned_ids = set(UserBadge.objects.filter(
        user=request.user).values_list('badge_id', flat=True))
    badges_data = [(b, b.id in earned_ids) for b in all_badges]
    return render(request, 'gamification/badges.html', {
        'badges_data': badges_data,
        'earned_count': len(earned_ids),
    })
