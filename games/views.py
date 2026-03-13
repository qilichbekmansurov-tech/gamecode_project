from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Count, Sum
import json
from .models import Game, Category, GameSession, Leaderboard
from accounts.models import CustomUser

# HOME / REDIRECT
def home(request):
    if not request.user.is_authenticated:
        return redirect('select_login')
    if request.user.is_admin_user():
        return redirect('admin_dashboard')
    return redirect('student_dashboard')

# STUDENT VIEWS
@login_required
def student_dashboard(request):
    if request.user.is_admin_user():
        return redirect('admin_dashboard')
    
    categories = Category.objects.all()
    recent_games = Game.objects.filter(is_active=True).order_by('-created_at')[:6]
    completed_sessions = GameSession.objects.filter(
        student=request.user, status='completed'
    ).select_related('game')
    completed_game_ids = [s.game.id for s in completed_sessions]
    
    total_points = request.user.points
    completed_count = completed_sessions.count()
    in_progress = GameSession.objects.filter(student=request.user, status='in_progress').count()
    
    leaderboard = CustomUser.objects.filter(role='student').order_by('-points')[:5]
    
    return render(request, 'games/student_dashboard.html', {
        'categories': categories,
        'recent_games': recent_games,
        'completed_game_ids': completed_game_ids,
        'total_points': total_points,
        'completed_count': completed_count,
        'in_progress': in_progress,
        'leaderboard': leaderboard,
    })

@login_required
def game_list(request):
    if request.user.is_admin_user():
        return redirect('admin_dashboard')
    
    category_id = request.GET.get('category')
    difficulty = request.GET.get('difficulty')
    language = request.GET.get('language')
    
    games = Game.objects.filter(is_active=True)
    if category_id:
        games = games.filter(category_id=category_id)
    if difficulty:
        games = games.filter(difficulty=difficulty)
    if language:
        games = games.filter(language=language)
    
    categories = Category.objects.all()
    completed_ids = list(GameSession.objects.filter(
        student=request.user, status='completed'
    ).values_list('game_id', flat=True))
    
    return render(request, 'games/game_list.html', {
        'games': games,
        'categories': categories,
        'completed_ids': completed_ids,
        'selected_category': category_id,
        'selected_difficulty': difficulty,
    })

@login_required
def play_game(request, game_id):
    game = get_object_or_404(Game, id=game_id, is_active=True)
    
    session, created = GameSession.objects.get_or_create(
        student=request.user,
        game=game,
        status='in_progress',
        defaults={'submitted_code': game.code_template}
    )
    
    if created:
        game.plays_count += 1
        game.save()
    
    hints = game.get_hints_list()
    
    return render(request, 'games/play_game.html', {
        'game': game,
        'session': session,
        'hints': hints,
    })

@login_required
def submit_code(request, game_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    game = get_object_or_404(Game, id=game_id)
    data = json.loads(request.body)
    submitted_code = data.get('code', '')
    
    session, _ = GameSession.objects.get_or_create(
        student=request.user,
        game=game,
        status='in_progress',
    )
    session.submitted_code = submitted_code
    session.attempts += 1

    import io, contextlib, re

    def normalize_text(code):
        lines = [line.strip() for line in code.strip().splitlines()]
        return '\n'.join(line for line in lines if line)

    def run_python(code):
        stdout = io.StringIO()
        try:
            with contextlib.redirect_stdout(stdout):
                exec(compile(code, '<string>', 'exec'), {})
            return stdout.getvalue().strip()
        except Exception:
            return None

    def extract_key_values(code):
        env = {}
        try:
            exec(compile(code, '<string>', 'exec'), env)
            return {k: v for k, v in env.items() if not k.startswith('__')}
        except Exception:
            return None

    def normalize_output(text):
        if text is None:
            return None
        return ' '.join(text.lower().split())

    def check_key_numbers(text1, text2):
        nums1 = set(re.findall(r'-?\d+\.?\d*', str(text1)))
        nums2 = set(re.findall(r'-?\d+\.?\d*', str(text2)))
        return nums1 == nums2 and len(nums1) > 0

    def check_keywords(text1, text2):
        """Har bir qator sozlari toliq mos kelishi kerak"""
        lines1 = [l.strip().lower() for l in text1.strip().splitlines() if l.strip()]
        lines2 = [l.strip().lower() for l in text2.strip().splitlines() if l.strip()]
        if len(lines1) != len(lines2):
            return False
        def get_words(line):
            return set(re.findall(r'[a-zA-Z\u0400-\u04ff\u0600-\u06ff]+', line))
        for l1, l2 in zip(lines1, lines2):
            if get_words(l1) != get_words(l2):
                return False
        return len(lines1) > 0

    is_correct = False
    lang = game.language

    if lang == 'python':
        sol_output = run_python(game.solution)
        sub_output = run_python(submitted_code)

        if sol_output is not None and sub_output is not None and sol_output != '':
            if sub_output == sol_output:
                is_correct = True
            elif normalize_output(sub_output) == normalize_output(sol_output):
                is_correct = True
            elif check_key_numbers(sub_output, sol_output):
                is_correct = True
            elif check_keywords(sub_output, sol_output):
                is_correct = True
        elif sol_output is None or sol_output == '':
            sol_vars = extract_key_values(game.solution)
            sub_vars = extract_key_values(submitted_code)
            if sol_vars and sub_vars:
                # Ikkala kodda ham mavjud umumiy o'zgaruvchilar qiymatlarini solishtir
                common_keys = set(sol_vars.keys()) & set(sub_vars.keys())
                if common_keys:
                    is_correct = all(
                        str(sol_vars[k]) == str(sub_vars[k])
                        for k in common_keys
                    )
                else:
                    is_correct = False
            else:
                is_correct = normalize_text(submitted_code) == normalize_text(game.solution)
        else:
            is_correct = normalize_text(submitted_code) == normalize_text(game.solution)

    elif lang in ['javascript', 'html']:
        is_correct = normalize_text(submitted_code) == normalize_text(game.solution)

    else:
        is_correct = normalize_text(submitted_code) == normalize_text(game.solution)

    if is_correct:
        session.status = 'completed'
        session.completed_at = timezone.now()
        session.score = max(game.points_reward - (session.attempts - 1) * 2, game.points_reward // 2)
        session.save()
        
        request.user.points += session.score
        request.user.save()
        
        return JsonResponse({
            'correct': True,
            'score': session.score,
            'message': 'Barakalla! Siz muvaffaqiyatli hal qildingiz!'
        })
    else:
        session.save()
        return JsonResponse({
            'correct': False,
            'message': "Hali to'g'ri emas. AI yordamidan foydalaning!",
            'attempts': session.attempts,
        })

@login_required
def leaderboard_view(request):
    students = CustomUser.objects.filter(role='student').order_by('-points')[:20]
    return render(request, 'games/leaderboard.html', {'students': students})

# ADMIN VIEWS
@login_required
def admin_dashboard(request):
    if not request.user.is_admin_user():
        return redirect('student_dashboard')
    
    total_games = Game.objects.count()
    active_games = Game.objects.filter(is_active=True).count()
    total_students = CustomUser.objects.filter(role='student').count()
    total_sessions = GameSession.objects.count()
    completed_sessions = GameSession.objects.filter(status='completed').count()
    
    recent_games = Game.objects.order_by('-created_at')[:5]
    popular_games = Game.objects.order_by('-plays_count')[:5]
    categories = Category.objects.annotate(game_count=Count('games'))
    
    return render(request, 'games/admin_dashboard.html', {
        'total_games': total_games,
        'active_games': active_games,
        'total_students': total_students,
        'total_sessions': total_sessions,
        'completed_sessions': completed_sessions,
        'recent_games': recent_games,
        'popular_games': popular_games,
        'categories': categories,
    })

@login_required
def admin_game_list(request):
    if not request.user.is_admin_user():
        return redirect('student_dashboard')
    games = Game.objects.all().select_related('category', 'created_by')
    return render(request, 'games/admin_game_list.html', {'games': games})

@login_required
def add_game(request):
    if not request.user.is_admin_user():
        return redirect('student_dashboard')
    
    categories = Category.objects.all()
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        category_id = request.POST.get('category')
        difficulty = request.POST.get('difficulty')
        language = request.POST.get('language')
        instructions = request.POST.get('instructions')
        code_template = request.POST.get('code_template', '')
        solution = request.POST.get('solution')
        hints = request.POST.get('hints', '')
        points_reward = int(request.POST.get('points_reward', 10))
        
        if not category_id:
            messages.error(request, 'Kategoriya tanlang!')
            return render(request, 'games/add_game.html', {'categories': categories})
        
        game = Game.objects.create(
            title=title, description=description,
            category_id=category_id, difficulty=difficulty,
            language=language, instructions=instructions,
            code_template=code_template, solution=solution,
            hints=hints, points_reward=points_reward,
            created_by=request.user,
        )
        
        if 'thumbnail' in request.FILES:
            game.thumbnail = request.FILES['thumbnail']
            game.save()
        
        messages.success(request, f'"{title}" o\'yini muvaffaqiyatli qo\'shildi!')
        return redirect('admin_game_list')
    
    return render(request, 'games/add_game.html', {'categories': categories})

@login_required
def edit_game(request, game_id):
    if not request.user.is_admin_user():
        return redirect('student_dashboard')
    
    game = get_object_or_404(Game, id=game_id)
    categories = Category.objects.all()
    
    if request.method == 'POST':
        game.title = request.POST.get('title')
        game.description = request.POST.get('description')
        game.category_id = request.POST.get('category')
        game.difficulty = request.POST.get('difficulty')
        game.language = request.POST.get('language')
        game.instructions = request.POST.get('instructions')
        game.code_template = request.POST.get('code_template', '')
        game.solution = request.POST.get('solution')
        game.hints = request.POST.get('hints', '')
        game.points_reward = int(request.POST.get('points_reward', 10))
        game.is_active = request.POST.get('is_active') == 'on'
        
        if 'thumbnail' in request.FILES:
            game.thumbnail = request.FILES['thumbnail']
        
        game.save()
        messages.success(request, "O'yin muvaffaqiyatli yangilandi!")
        return redirect('admin_game_list')
    
    return render(request, 'games/edit_game.html', {'game': game, 'categories': categories})

@login_required
def delete_game(request, game_id):
    if not request.user.is_admin_user():
        return JsonResponse({'error': "Ruxsat yo'q"}, status=403)
    game = get_object_or_404(Game, id=game_id)
    game.delete()
    return JsonResponse({'success': True})

@login_required
def manage_categories(request):
    if not request.user.is_admin_user():
        return redirect('student_dashboard')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        icon = request.POST.get('icon', '🎮')
        color = request.POST.get('color', '#6366f1')
        Category.objects.create(name=name, description=description, icon=icon, color=color)
        messages.success(request, "Kategoriya qo'shildi!")
        return redirect('manage_categories')
    
    categories = Category.objects.annotate(game_count=Count('games'))
    return render(request, 'games/manage_categories.html', {'categories': categories})

@login_required
def admin_students(request):
    if not request.user.is_admin_user():
        return redirect('student_dashboard')
    students = CustomUser.objects.filter(role='student').order_by('-points')
    return render(request, 'games/admin_students.html', {'students': students})
