import subprocess
import json
import time
import sys
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Challenge, Submission, MiniGame, MiniGameScore


class ChallengeListView(LoginRequiredMixin, ListView):
    model = Challenge
    template_name = 'challenges/challenge_list.html'
    context_object_name = 'challenges'

    def get_queryset(self):
        qs = Challenge.objects.filter(is_active=True)
        diff = self.request.GET.get('difficulty')
        lang = self.request.GET.get('lang')
        if diff:
            qs = qs.filter(difficulty=diff)
        if lang:
            qs = qs.filter(language=lang)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        solved_ids = set(Submission.objects.filter(
            student=user, passed=True).values_list('challenge_id', flat=True))
        ctx['solved_ids'] = solved_ids
        return ctx


@login_required
def challenge_detail(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk, is_active=True)
    user_submissions = Submission.objects.filter(
        student=request.user, challenge=challenge).order_by('-submitted_at')[:10]
    best = user_submissions.filter(passed=True).first()
    context = {
        'challenge': challenge,
        'submissions': user_submissions,
        'best_submission': best,
        'already_solved': best is not None,
    }
    return render(request, 'challenges/challenge_detail.html', context)


def run_python_code(code, test_cases):
    """Run Python code against test cases using subprocess."""
    results = []
    passed = 0

    for tc in test_cases:
        test_code = code + '\n\n'
        test_code += f"result = solution({tc.get('input', '')})" + '\n'
        test_code += f"expected = {tc.get('expected', '')}" + '\n'
        test_code += "print('PASS' if result == expected else f'FAIL: got ' + str(result))" + '\n'

        start = time.time()
        try:
            proc = subprocess.run(
                [sys.executable, '-c', test_code],
                capture_output=True, text=True, timeout=5
            )
            elapsed = time.time() - start
            output = proc.stdout.strip()
            is_pass = output.startswith('PASS')
            if is_pass:
                passed += 1
            results.append({
                'input': tc.get('input'),
                'expected': tc.get('expected'),
                'passed': is_pass,
                'output': output,
                'time': round(elapsed, 3),
            })
        except subprocess.TimeoutExpired:
            results.append({
                'input': tc.get('input'),
                'passed': False,
                'output': 'Time Limit Exceeded',
                'time': 5.0,
            })
        except Exception as e:
            results.append({
                'input': tc.get('input'),
                'passed': False,
                'output': str(e),
                'time': 0,
            })

    return results, passed


@login_required
def submit_challenge(request, pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    challenge = get_object_or_404(Challenge, pk=pk)
    code = request.POST.get('code', '')

    if not code.strip():
        return JsonResponse({'error': 'Empty code'}, status=400)

    test_cases = challenge.test_cases or []
    total = len(test_cases)

    if challenge.language == 'python' and total > 0:
        results, passed_count = run_python_code(code, test_cases)
        all_passed = passed_count == total
    else:
        results = []
        passed_count = 0
        all_passed = False

    score = (passed_count / total * 100) if total > 0 else 0

    sub = Submission.objects.create(
        student=request.user,
        challenge=challenge,
        code=code,
        status='passed' if all_passed else 'failed',
        passed=all_passed,
        score=score,
        tests_passed=passed_count,
        tests_total=total,
        output=json.dumps(results),
    )

    if all_passed:
        already_solved = Submission.objects.filter(
            student=request.user, challenge=challenge,
            passed=True, pk__lt=sub.pk).exists()
        if not already_solved:
            request.user.add_xp(challenge.xp_reward, f'Solved: {challenge.title}')
            request.user.total_challenges_solved += 1
            request.user.save(update_fields=['total_challenges_solved'])
            from apps.gamification.utils import check_and_award_badges
            check_and_award_badges(request.user)

    return JsonResponse({
        'passed': all_passed,
        'score': score,
        'tests_passed': passed_count,
        'tests_total': total,
        'results': results,
        'xp_earned': challenge.xp_reward if all_passed else 0,
    })


@login_required
def minigame_list(request):
    games = MiniGame.objects.filter(is_active=True)
    return render(request, 'challenges/minigame_list.html', {'games': games})


@login_required
def minigame_play(request, pk):
    game = get_object_or_404(MiniGame, pk=pk, is_active=True)
    return render(request, 'challenges/minigame_play.html', {'game': game})
