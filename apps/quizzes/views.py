import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.conf import settings
from .models import Quiz, Question, Choice, QuizAttempt, AttemptAnswer


@login_required
def quiz_start(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    best = QuizAttempt.objects.filter(
        user=request.user, quiz=quiz, passed=True).first()
    questions = quiz.questions.prefetch_related('choices').all()
    context = {
        'quiz': quiz,
        'questions': questions,
        'best_attempt': best,
        'already_passed': best is not None,
    }
    return render(request, 'quizzes/quiz.html', context)


@login_required
def quiz_submit(request, pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    quiz = get_object_or_404(Quiz, pk=pk)
    data = json.loads(request.body)
    answers_data = data.get('answers', {})
    time_taken = data.get('time_taken', quiz.time_limit)

    questions = quiz.questions.prefetch_related('choices').all()
    total = questions.count()
    correct = 0

    attempt = QuizAttempt.objects.create(
        user=request.user,
        quiz=quiz,
        time_taken=time_taken,
        completed_at=timezone.now()
    )

    for question in questions:
        chosen_id = answers_data.get(str(question.id))
        if chosen_id:
            try:
                choice = Choice.objects.get(id=int(chosen_id), question=question)
                is_correct = choice.is_correct
                if is_correct:
                    correct += 1
                AttemptAnswer.objects.create(
                    attempt=attempt,
                    question=question,
                    selected_choice=choice,
                    is_correct=is_correct
                )
            except Choice.DoesNotExist:
                pass

    score = (correct / total * 100) if total > 0 else 0
    passed = score >= quiz.passing_score
    half_time = quiz.time_limit / 2
    speed_bonus = passed and time_taken <= half_time

    xp_earned = 0
    if passed:
        xp_earned += quiz.xp_reward
        already = QuizAttempt.objects.filter(
            user=request.user, quiz=quiz, passed=True, pk__lt=attempt.pk).exists()
        if not already:
            request.user.add_xp(quiz.xp_reward, f'Passed quiz: {quiz.title}')
            if speed_bonus:
                request.user.add_xp(quiz.speed_bonus_xp, 'Speed bonus!')
                xp_earned += quiz.speed_bonus_xp
            request.user.total_quizzes_passed += 1
            request.user.save(update_fields=['total_quizzes_passed'])
            from apps.gamification.utils import check_and_award_badges
            check_and_award_badges(request.user)

    attempt.score = score
    attempt.passed = passed
    attempt.speed_bonus = speed_bonus
    attempt.xp_earned = xp_earned
    attempt.save()

    questions_result = []
    for q in questions:
        correct_choice = q.choices.filter(is_correct=True).first()
        user_answer = attempt.answers.filter(question=q).first()
        questions_result.append({
            'question': q.text,
            'explanation': q.explanation,
            'correct': correct_choice.text if correct_choice else '',
            'user_correct': user_answer.is_correct if user_answer else False,
        })

    return JsonResponse({
        'score': round(score, 1),
        'passed': passed,
        'correct': correct,
        'total': total,
        'speed_bonus': speed_bonus,
        'xp_earned': xp_earned,
        'questions': questions_result,
    })
