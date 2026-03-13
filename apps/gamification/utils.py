from django.conf import settings
from .models import Badge, UserBadge
from apps.notifications.models import Notification


def check_and_award_badges(user):
    """Check all badge conditions and award any earned badges."""
    badges = Badge.objects.filter(is_active=True)
    already_earned = set(UserBadge.objects.filter(
        user=user).values_list('badge_id', flat=True))

    for badge in badges:
        if badge.id in already_earned:
            continue

        earned = False
        key = badge.condition_key
        val = badge.condition_value

        if key == 'lessons_completed':
            earned = user.total_lessons_completed >= val
        elif key == 'challenges_solved':
            earned = user.total_challenges_solved >= val
        elif key == 'quizzes_passed':
            earned = user.total_quizzes_passed >= val
        elif key == 'streak_days':
            earned = user.streak_days >= val
        elif key == 'xp_total':
            earned = user.xp >= val
        elif key == 'first_login':
            earned = True

        if earned:
            UserBadge.objects.create(user=user, badge=badge)
            user.add_xp(badge.xp_reward, f'Badge: {badge.name}')
            Notification.objects.create(
                user=user,
                title='New Badge!',
                message=f'You earned the "{badge.name}" badge! +{badge.xp_reward} XP',
                notification_type='badge',
            )
