import json
import urllib.request
import urllib.error
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import DetailView, UpdateView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.conf import settings
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

from .models import User, XPLog
from .forms import RegisterForm, LoginForm, ProfileUpdateForm
from apps.gamification.models import Badge, UserBadge


# ─── AUTH ────────────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            user.update_streak()
            user.add_xp(settings.XP_DAILY_LOGIN, 'Birinchi kirish')
            messages.success(request, f'CodeQuest ga xush kelibsiz, {user.username}! 🎮')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            days = user.update_streak()
            if days > 0:
                user.add_xp(settings.XP_DAILY_LOGIN, f'Kunlik kirish seriyasi: {days} kun')
                messages.success(request, f'Xush kelibsiz! Seriya: {days} kun 🔥')
            return redirect(request.GET.get('next', 'dashboard'))
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# ─── DASHBOARD ──────────────────────────────────────────────────────────────

@login_required
def dashboard_view(request):
    user = request.user
    top_students = User.objects.filter(role='student').order_by('-xp')[:7]
    recent_xp    = XPLog.objects.filter(user=user).order_by('-created_at')[:8]
    context = {
        'top_students': top_students,
        'recent_xp':    recent_xp,
        'xp_progress':  user.level_progress_percent,
    }
    return render(request, 'accounts/dashboard.html', context)


# ─── PROFILE ────────────────────────────────────────────────────────────────

@login_required
def profile_view(request, username=None):
    if username:
        profile_user = get_object_or_404(User, username=username)
    else:
        profile_user = request.user
    badges  = UserBadge.objects.filter(user=profile_user).select_related('badge')
    xp_logs = XPLog.objects.filter(user=profile_user).order_by('-created_at')[:20]
    context = {
        'profile_user':   profile_user,
        'badges':         badges,
        'xp_logs':        xp_logs,
        'is_own_profile': profile_user == request.user,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil yangilandi!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/profile_edit.html', {'form': form})


# ─── LEADERBOARD ────────────────────────────────────────────────────────────

class LeaderboardView(LoginRequiredMixin, ListView):
    model = User
    template_name = 'gamification/leaderboard.html'
    context_object_name = 'students'
    paginate_by = 20

    def get_queryset(self):
        return User.objects.filter(role='student').order_by('-xp').select_related()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['user_rank'] = User.objects.filter(
            role='student', xp__gt=self.request.user.xp).count() + 1
        return ctx


# ─── AI CHAT ────────────────────────────────────────────────────────────────

@login_required
def ai_chat_view(request):
    """AI Chat sahifasi — Grok API bilan."""
    has_key = bool(settings.GROK_API_KEY)
    return render(request, 'accounts/ai_chat.html', {'has_grok_key': has_key})


@login_required
@require_POST
def ai_chat_api(request):
    """
    POST /api/ai-chat/
    Body: { "messages": [...], "context": "general|quiz_error" }
    """
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'JSON xatosi'}, status=400)

    user_messages = data.get('messages', [])
    context_type  = data.get('context', 'general')  # 'general' | 'quiz_error'

    if not user_messages:
        return JsonResponse({'error': 'Xabar bo\'sh'}, status=400)

    api_key = settings.GROK_API_KEY
    if not api_key:
        return JsonResponse({
            'error': 'Grok API key sozlanmagan. Admin panelida .env fayliga GROK_API_KEY qo\'shing.'
        }, status=503)

    # System prompt
    if context_type == 'quiz_error':
        system_prompt = (
            "Siz CodeQuest ta'lim platformasining AI yordamchisisiz. "
            "Talabaning dasturlash testidagi xatosini o'zbek tilida qisqacha (3-5 jumla) tushuntiring. "
            "Nima uchun xato bo'lganini va to'g'ri javobni izohlab bering. "
            "Amaliy maslahat bering. Faqat tushuntirish yozing, ortiqcha narsa emas."
        )
    else:
        system_prompt = (
            "Siz CodeQuest dasturlash ta'lim platformasining AI yordamchisisiz. "
            "Talabalar sizga dasturlash bo'yicha savollar berishadi. "
            "Javoblaringizni o'zbek tilida, aniq, qisqa va tushunarli yozing. "
            "Kod misollarini ``` blokida keltiring. "
            "Murakkab konseptlarni oddiy so'zlar bilan tushuntiring. "
            "Har doim do'stona va rag'batlantiruvchi ohangda gaplashing. "
            f"Hozirgi foydalanuvchi: {request.user.username} (daraja: {request.user.level})."
        )

    payload = {
        'model':      settings.GROK_MODEL,
        'messages':   [{'role': 'system', 'content': system_prompt}] + user_messages,
        'max_tokens': 800,
        'temperature': 0.7,
    }

    try:
        req = urllib.request.Request(
            settings.GROK_API_URL,
            data=json.dumps(payload).encode(),
            headers={
                'Content-Type':  'application/json',
                'Authorization': f'Bearer {api_key}',
            },
            method='POST',
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode())

        reply = result['choices'][0]['message']['content']
        return JsonResponse({'reply': reply, 'success': True})

    except urllib.error.HTTPError as e:
        body = e.read().decode()
        return JsonResponse({'error': f'API xatosi ({e.code}): {body}'}, status=502)
    except urllib.error.URLError as e:
        return JsonResponse({'error': f'Ulanish xatosi: {e.reason}'}, status=503)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ─── STATS API (login sahifasi uchun) ────────────────────────────────────────

def stats_api(request):
    """Umumiy statistika — login sahifasida ishlatiladi."""
    from django.db.models import Sum
    students  = User.objects.filter(role='student').count()
    total_xp  = User.objects.aggregate(s=Sum('xp'))['s'] or 0
    return JsonResponse({'students': students, 'total_xp': total_xp})
