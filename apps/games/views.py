import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Max, Count

from apps.challenges.models import GameScore

# XP multiplier har bir o'yin uchun
GAME_XP = {
    'puzzle':     {'per_level': 10, 'max': 50},
    'memory':     {'per_level': 15, 'max': 25},
    'bugfinder':  {'per_level': 8,  'max': 40},
    'loop':       {'per_level': 6,  'max': 35},
    'js':         {'per_level': 50, 'max': 50},
    'html':       {'per_level': 40, 'max': 40},
    'calculator': {'per_level': 80, 'max': 80},
    'python':     {'per_level': 35, 'max': 35},
    'blocks':     {'per_level': 30, 'max': 30},
}


@login_required
def hub(request):
    # Foydalanuvchining shaxsiy rekordlari
    user_bests = {}
    for gid in GAME_XP:
        pb = GameScore.get_personal_best(request.user, gid)
        user_bests[gid] = pb.score if pb else 0

    # Umumiy top 5 o'yinchilar (barcha o'yinlar bo'yicha)
    from django.db.models import Sum
    top_players = (
        GameScore.objects
        .values('user__username', 'user__level')
        .annotate(total=Sum('xp_earned'))
        .order_by('-total')[:5]
    )

    context = {
        'user_bests': user_bests,
        'top_players': list(top_players),
    }
    return render(request, 'games/hub.html', context)


@login_required
def js_playground(request):
    return render(request, 'games/js_playground.html')


@login_required
def html_builder(request):
    return render(request, 'games/html_builder.html')


@login_required
def calculator(request):
    return render(request, 'games/calculator.html')


@login_required
def python_quiz(request):
    return render(request, 'games/python_quiz.html')


@login_required
def code_blocks(request):
    return render(request, 'games/code_blocks.html')


@login_required
def puzzle(request):
    lb = GameScore.get_leaderboard('puzzle', 10)
    pb = GameScore.get_personal_best(request.user, 'puzzle')
    return render(request, 'games/puzzle.html', {'leaderboard': lb, 'personal_best': pb})


@login_required
def memory(request):
    lb = GameScore.get_leaderboard('memory', 10)
    pb = GameScore.get_personal_best(request.user, 'memory')
    return render(request, 'games/memory.html', {'leaderboard': lb, 'personal_best': pb})


@login_required
def loop_simulator(request):
    lb = GameScore.get_leaderboard('loop', 10)
    pb = GameScore.get_personal_best(request.user, 'loop')
    return render(request, 'games/loop_simulator.html', {'leaderboard': lb, 'personal_best': pb})


@login_required
def bugfinder(request):
    lb = GameScore.get_leaderboard('bugfinder', 10)
    pb = GameScore.get_personal_best(request.user, 'bugfinder')
    return render(request, 'games/bugfinder.html', {'leaderboard': lb, 'personal_best': pb})


# ─── API ────────────────────────────────────────────────────────────────────

@login_required
@require_POST
def save_score(request):
    """O'yin natijasini saqlash API endpoint."""
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, Exception):
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    game_id   = data.get('game_id', '')
    score     = int(data.get('score', 0))
    max_score = int(data.get('max_score', 0))
    time_sec  = float(data.get('time_sec', 0.0))

    valid_games = [g[0] for g in GameScore.GAME_CHOICES]
    if game_id not in valid_games:
        return JsonResponse({'error': 'Invalid game_id'}, status=400)

    # XP hisoblash
    cfg = GAME_XP.get(game_id, {'per_level': 5, 'max': 50})
    if max_score > 0:
        xp_earned = int(cfg['max'] * score / max_score)
    else:
        xp_earned = 0

    # Rekord saqlash
    gs = GameScore.objects.create(
        user=request.user,
        game_id=game_id,
        score=score,
        max_score=max_score,
        time_sec=time_sec,
        xp_earned=xp_earned,
    )

    # Foydalanuvchiga XP qo'shish
    if xp_earned > 0:
        request.user.add_xp(xp_earned, f'O\'yin: {gs.get_game_id_display()}')

    # Shaxsiy rekord yangilandimi?
    pb = GameScore.objects.filter(
        user=request.user, game_id=game_id
    ).order_by('-score').first()
    is_new_record = (pb and pb.pk == gs.pk)

    # Yangilangan leaderboard
    lb = GameScore.get_leaderboard(game_id, 10)

    return JsonResponse({
        'success': True,
        'xp_earned': xp_earned,
        'is_new_record': is_new_record,
        'total_xp': request.user.xp,
        'leaderboard': lb,
    })


@login_required
def leaderboard_api(request, game_id):
    """O'yin leaderboard JSON."""
    valid_games = [g[0] for g in GameScore.GAME_CHOICES]
    if game_id not in valid_games:
        return JsonResponse({'error': 'Invalid game_id'}, status=400)

    lb = GameScore.get_leaderboard(game_id, 10)
    pb = GameScore.get_personal_best(request.user, game_id)
    return JsonResponse({
        'leaderboard': lb,
        'personal_best': pb.score if pb else 0,
    })
