from django.shortcuts import render
from django.http import JsonResponse, StreamingHttpResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json
import requests
from games.models import Game, GameSession

def call_groq_api(messages, system_prompt=""):
    headers = {
        'Authorization': f'Bearer {settings.GROQ_API_KEY}',
        'Content-Type': 'application/json',
    }

    msgs = []
    if system_prompt:
        msgs.append({'role': 'system', 'content': system_prompt})
    msgs.extend(messages)

    payload = {
        'model': settings.GROQ_MODEL,
        'messages': msgs,
        'max_tokens': 1500,
        'temperature': 0.7,
    }

    try:
        response = requests.post(settings.GROQ_API_URL, headers=headers, json=payload, timeout=30)
        if not response.ok:
            return f"AI xatolik [{response.status_code}]: {response.text}"
        data = response.json()
        return data['choices'][0]['message']['content']
    except requests.exceptions.RequestException as e:
        return f"AI xizmati bilan bog'lanishda xatolik: {str(e)}"
    except (KeyError, IndexError) as e:
        return f"AI javob formatida xatolik: {str(e)}"

@login_required
def ai_chat(request):
    return render(request, 'ai_assistant/chat.html')

@login_required
def ai_analyze_code(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    data = json.loads(request.body)
    game_id = data.get('game_id')
    user_code = data.get('code', '')
    error_message = data.get('error', '')
    
    try:
        game = Game.objects.get(id=game_id)
    except Game.DoesNotExist:
        return JsonResponse({'error': 'O\'yin topilmadi'}, status=404)
    
    system_prompt = """Siz o'zbek tilida dasturlash o'qituvchisisiz. 
    Talabalarning kodlarini tahlil qilib, ularga o'zbek tilida tushuncha bering.
    Javobingiz quyidagi formatda bo'lsin:
    1. Xatoni tushuntirish (oddiy tilda)
    2. To'g'ri yechim yo'nalishi (to'liq javobni bermang, yo'nalish bering)
    3. Maslahat va dalda
    Kodning to'liq javobini bermang, faqat yo'nalish va tushuntirish bering."""
    
    user_message = f"""O'yin: {game.title}
Dasturlash tili: {game.language}
Topshiriq: {game.instructions}

Talabaning kodi:
```{game.language}
{user_code}
```

Xato xabari: {error_message if error_message else 'Ko\'rinadigan xato yo\'q, lekin natija noto\'g\'ri'}

Iltimos, tahlil qilib tushuntiring."""
    
    response = call_groq_api(
        [{'role': 'user', 'content': user_message}],
        system_prompt
    )

    # Save feedback to session
    session = GameSession.objects.filter(
        student=request.user, game=game, status='in_progress'
    ).first()
    if session:
        session.ai_feedback = response
        session.save()
    
    return JsonResponse({'analysis': response})

@login_required
def ai_chat_message(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    data = json.loads(request.body)
    message = data.get('message', '')
    history = data.get('history', [])
    
    if not message.strip():
        return JsonResponse({'error': 'Xabar bo\'sh'}, status=400)
    
    system_prompt = """Siz GameCode loyihasining AI yordamchisisiz. 
    Dasturlash bo'yicha savollarga o'zbek tilida javob bering.
    Qisqa, aniq va tushunarli javoblar bering.
    Kodli misollar berganingizda markdown format ishlating.
    Faqat dasturlash, texnologiya va o'rganish haqida gaplashing."""
    
    messages = history[-10:]  # Last 10 messages for context
    messages.append({'role': 'user', 'content': message})
    
    response = call_groq_api(messages, system_prompt)

    return JsonResponse({'response': response})

@login_required
def ai_hint(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    data = json.loads(request.body)
    game_id = data.get('game_id')
    user_code = data.get('code', '')
    attempt_number = data.get('attempt', 1)
    
    try:
        game = Game.objects.get(id=game_id)
    except Game.DoesNotExist:
        return JsonResponse({'error': 'O\'yin topilmadi'}, status=404)
    
    system_prompt = """Siz dasturlash ustasisiz. 
    Talabaga to'liq javobni bermay, faqat kichik maslahat bering.
    O'zbek tilida qisqa va aniq bo'ling."""
    
    user_message = f"""O'yin: {game.title} ({game.language})
Urinish soni: {attempt_number}
Talaba kodi: ```{game.language}\n{user_code}\n```
Unga {attempt_number}-urinish uchun mos maslahat bering."""
    
    response = call_groq_api(
        [{'role': 'user', 'content': user_message}],
        system_prompt
    )

    return JsonResponse({'hint': response})
