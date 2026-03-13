from django.core.management.base import BaseCommand
from games.models import Category, Game
from accounts.models import CustomUser

class Command(BaseCommand):
    help = "O'yinlar va kategoriyalarni bazaga qo'shadi"

    def handle(self, *args, **kwargs):
        admin = CustomUser.objects.filter(is_superuser=True).first() or CustomUser.objects.first()

        cat_python, _ = Category.objects.get_or_create(
            name='Python',
            defaults={'description': 'Python dasturlash tili', 'icon': '🐍', 'color': '#3776ab'}
        )
        cat_js, _ = Category.objects.get_or_create(
            name='JavaScript',
            defaults={'description': 'JavaScript dasturlash tili', 'icon': '⚡', 'color': '#f7df1e'}
        )
        cat_html, _ = Category.objects.get_or_create(
            name='HTML/CSS',
            defaults={'description': 'Veb sahifalar yaratish', 'icon': '🌐', 'color': '#e34f26'}
        )
        cat_logic, _ = Category.objects.get_or_create(
            name='Mantiq',
            defaults={'description': 'Mantiqiy masalalar', 'icon': '🧠', 'color': '#9c27b0'}
        )

        games = [
            # === PYTHON ===
            {
                'title': 'Salom Dunyo!',
                'description': 'Birinchi Python dasturingizni yozing',
                'category': cat_python, 'difficulty': 'easy', 'language': 'python',
                'instructions': 'Ekranga "Salom, Dunyo!" deb chiqaradigan Python kodi yozing.\n\nMaslahat: print() funksiyasidan foydalaning.',
                'code_template': '# Bu yerga kodingizni yozing\n',
                'solution': 'print("Salom, Dunyo!")',
                'hints': 'print() funksiyasidan foydalaning\nMatnni qoshtirnoq ichiga oling',
                'points_reward': 10, 'time_limit': 180,
            },
            {
                'title': 'Sonlar Yigindisi',
                'description': '1 dan 10 gacha sonlar yigindisi',
                'category': cat_python, 'difficulty': 'easy', 'language': 'python',
                'instructions': '1 dan 10 gacha bolgan barcha sonlarning yigindisini hisoblang.\n\nJavob: 55',
                'code_template': '# 1 dan 10 gacha sonlar yigindisi\n',
                'solution': 'print(sum(range(1, 11)))',
                'hints': 'range() funksiyasidan foydalaning\nsum() funksiyasi yigindini hisoblaydi',
                'points_reward': 15, 'time_limit': 240,
            },
            {
                'title': 'Juft yoki Toq',
                'description': 'Son juft yoki toq ekanini aniqlang',
                'category': cat_python, 'difficulty': 'easy', 'language': 'python',
                'instructions': '7 soni juft yoki toq ekanligini tekshiring.\n\nJavob: Toq',
                'code_template': 'son = 7\n# Tekshiruvni yozing\n',
                'solution': 'son = 7\nif son % 2 == 0:\n    print("Juft")\nelse:\n    print("Toq")',
                'hints': '% (modul) operatoridan foydalaning\nAgar son % 2 == 0 bolsa juft',
                'points_reward': 20, 'time_limit': 300,
            },
            {
                'title': 'Royxat Tartiblash',
                'description': 'Royxatni tartiblab chiqaring',
                'category': cat_python, 'difficulty': 'medium', 'language': 'python',
                'instructions': '[3, 1, 4, 1, 5, 9, 2, 6] royxatini osish tartibida tartiblang.\n\nJavob: [1, 1, 2, 3, 4, 5, 6, 9]',
                'code_template': 'royxat = [3, 1, 4, 1, 5, 9, 2, 6]\n# Tartiblang\n',
                'solution': 'royxat = [3, 1, 4, 1, 5, 9, 2, 6]\nroyxat.sort()\nprint(royxat)',
                'hints': '.sort() metodi royxatni ozgartiradi\nsorted() yangi royxat qaytaradi',
                'points_reward': 25, 'time_limit': 300,
            },
            {
                'title': 'Faktorial',
                'description': 'Faktorial hisoblang',
                'category': cat_python, 'difficulty': 'medium', 'language': 'python',
                'instructions': '5 sonining faktorialini hisoblang.\n\n5! = 5 x 4 x 3 x 2 x 1 = 120',
                'code_template': '# 5 faktorial\n',
                'solution': 'natija = 1\nfor i in range(1, 6):\n    natija *= i\nprint(natija)',
                'hints': 'For tsiklidan foydalaning\nHar bir qadamda natijani kopaytiring',
                'points_reward': 30, 'time_limit': 360,
            },
            {
                'title': 'Palindrom',
                'description': "So'z palindrom ekanini tekshiring",
                'category': cat_python, 'difficulty': 'medium', 'language': 'python',
                'instructions': '"level" sozi palindrom ekanini tekshiring.\n\nJavob: True',
                'code_template': 'soz = "level"\n# Palindromni tekshiring\n',
                'solution': 'soz = "level"\nprint(soz == soz[::-1])',
                'hints': "[::-1] so'zni teskari o'giradi\nTeskari so'z asl so'zga teng bo'lsa palindrom",
                'points_reward': 35, 'time_limit': 360,
            },
            {
                'title': 'FizzBuzz',
                'description': 'Klassik FizzBuzz masalasi',
                'category': cat_python, 'difficulty': 'hard', 'language': 'python',
                'instructions': '1 dan 20 gacha sonlarni chiqaring.\n3 ga bolinadigan: "Fizz"\n5 ga bolinadigan: "Buzz"\nIkkisiga ham: "FizzBuzz"',
                'code_template': '# FizzBuzz\n',
                'solution': 'for i in range(1, 21):\n    if i % 15 == 0:\n        print("FizzBuzz")\n    elif i % 3 == 0:\n        print("Fizz")\n    elif i % 5 == 0:\n        print("Buzz")\n    else:\n        print(i)',
                'hints': 'Avval 15 ga bolinishini tekshiring\nKeyin 3 va 5 ni alohida tekshiring',
                'points_reward': 50, 'time_limit': 480,
            },
            {
                'title': 'Tub Son Tekshirish',
                'description': 'Tub son ekanini tekshiring',
                'category': cat_python, 'difficulty': 'hard', 'language': 'python',
                'instructions': '17 soni tub son ekanini tekshiring.\n\nJavob: Tub son',
                'code_template': 'son = 17\n# Tub son ekanini tekshiring\n',
                'solution': 'son = 17\nif son < 2:\n    print("Tub emas")\nelse:\n    tub = True\n    for i in range(2, int(son**0.5) + 1):\n        if son % i == 0:\n            tub = False\n            break\n    print("Tub son" if tub else "Tub emas")',
                'hints': '2 dan sonning kvadrat ildizigacha tekshiring\nBirorta bouvchi topilsa tub emas',
                'points_reward': 60, 'time_limit': 600,
            },
            {
                'title': 'Teskari Matn',
                'description': 'Matnni teskari chiqaring',
                'category': cat_python, 'difficulty': 'easy', 'language': 'python',
                'instructions': '"Python" sozini teskari oqib chiqaring.\n\nJavob: nohtyP',
                'code_template': 'matn = "Python"\n# Teskari chiqaring\n',
                'solution': 'matn = "Python"\nprint(matn[::-1])',
                'hints': '[::-1] matni teskari aylantiradi',
                'points_reward': 15, 'time_limit': 240,
            },

            # === JAVASCRIPT ===
            {
                'title': 'JS: Salom Dunyo',
                'description': 'JavaScript da birinchi dastur',
                'category': cat_js, 'difficulty': 'easy', 'language': 'javascript',
                'instructions': 'console.log yordamida "Salom JavaScript!" deb chiqaring.',
                'code_template': '// Bu yerga kod yozing\n',
                'solution': 'console.log("Salom JavaScript!")',
                'hints': 'console.log() funksiyasidan foydalaning',
                'points_reward': 10, 'time_limit': 180,
            },
            {
                'title': "JS: O'zgaruvchilar",
                'description': 'let va const ishlatish',
                'category': cat_js, 'difficulty': 'easy', 'language': 'javascript',
                'instructions': 'ism nomli ozgaruvchi yarating, "Ali" bering va "Ism: Ali" chiqaring.',
                'code_template': "// O'zgaruvchi yarating\n",
                'solution': 'let ism = "Ali"\nconsole.log("Ism: " + ism)',
                'hints': 'let yoki const ishlatib ozgaruvchi yarating\nQoshish uchun + dan foydalaning',
                'points_reward': 15, 'time_limit': 240,
            },
            {
                'title': 'JS: Massiv Uzunligi',
                'description': 'Massiv elementlari sonini toping',
                'category': cat_js, 'difficulty': 'medium', 'language': 'javascript',
                'instructions': '["olma", "nok", "uzum", "shaftoli"] massivining uzunligini chiqaring.\n\nJavob: 4',
                'code_template': 'let mevalar = ["olma", "nok", "uzum", "shaftoli"]\n// Uzunlikni chiqaring\n',
                'solution': 'let mevalar = ["olma", "nok", "uzum", "shaftoli"]\nconsole.log(mevalar.length)',
                'hints': '.length xususiyati massiv uzunligini beradi',
                'points_reward': 20, 'time_limit': 300,
            },
            {
                'title': 'JS: Funksiya',
                'description': 'Oddiy funksiya yozing',
                'category': cat_js, 'difficulty': 'medium', 'language': 'javascript',
                'instructions': 'ikkiSonniQosh(a, b) funksiyasi yarating va 3+5 ni chiqaring.\n\nJavob: 8',
                'code_template': '// Funksiya yarating\n',
                'solution': 'function ikkiSonniQosh(a, b) {\n    return a + b\n}\nconsole.log(ikkiSonniQosh(3, 5))',
                'hints': 'function kalit sozidan foydalaning\nreturn qiymat qaytaradi',
                'points_reward': 30, 'time_limit': 360,
            },

            # === HTML ===
            {
                'title': 'HTML: Sarlavha',
                'description': 'HTML sarlavha tegini yozing',
                'category': cat_html, 'difficulty': 'easy', 'language': 'html',
                'instructions': 'H1 tegida "Mening sahifam" deb yozing.',
                'code_template': '<!-- Bu yerga HTML yozing -->\n',
                'solution': '<h1>Mening sahifam</h1>',
                'hints': '<h1> va </h1> teglaridan foydalaning',
                'points_reward': 10, 'time_limit': 180,
            },
            {
                'title': "HTML: Ro'yxat",
                'description': 'Tartibsiz royxat yarating',
                'category': cat_html, 'difficulty': 'easy', 'language': 'html',
                'instructions': '<ul> tegi ichida 3 ta <li>: Python, JavaScript, HTML',
                'code_template': "<!-- Ro'yxat yarating -->\n",
                'solution': '<ul>\n<li>Python</li>\n<li>JavaScript</li>\n<li>HTML</li>\n</ul>',
                'hints': '<ul> tartibsiz royxat\n<li> har bir element',
                'points_reward': 15, 'time_limit': 240,
            },
            {
                'title': 'HTML: Havola',
                'description': 'HTML havola yarating',
                'category': cat_html, 'difficulty': 'medium', 'language': 'html',
                'instructions': 'google.com ga olib boradigan "Google" deb yozilgan havola yarating.',
                'code_template': '<!-- Havola yarating -->\n',
                'solution': '<a href="https://google.com">Google</a>',
                'hints': '<a> tegi havola yaratadi\nhref atributi manzilni bildiradi',
                'points_reward': 20, 'time_limit': 300,
            },

            # === MANTIQ ===
            {
                'title': 'Eng Katta Son',
                'description': 'Uchta sondan eng kattasini toping',
                'category': cat_logic, 'difficulty': 'easy', 'language': 'python',
                'instructions': 'a=15, b=42, c=7 sonlaridan eng kattasini chiqaring.\n\nJavob: 42',
                'code_template': 'a = 15\nb = 42\nc = 7\n# Eng kattasini toping\n',
                'solution': 'a = 15\nb = 42\nc = 7\nprint(max(a, b, c))',
                'hints': 'max() funksiyasi eng katta qiymatni qaytaradi',
                'points_reward': 20, 'time_limit': 300,
            },
            {
                'title': "Sozlar Sonagichi",
                'description': 'Matndagi sozlar sonini toping',
                'category': cat_logic, 'difficulty': 'medium', 'language': 'python',
                'instructions': '"python juda qiziqarli dasturlash tili" matnidagi sozlar sonini chiqaring.\n\nJavob: 5',
                'code_template': 'matn = "python juda qiziqarli dasturlash tili"\n# Sozlar sonini hisoblang\n',
                'solution': 'matn = "python juda qiziqarli dasturlash tili"\nprint(len(matn.split()))',
                'hints': '.split() matnni sozlarga ajratadi\nlen() elementlar sonini beradi',
                'points_reward': 30, 'time_limit': 360,
            },
        ]

        added = 0
        for g in games:
            if not Game.objects.filter(title=g['title']).exists():
                Game.objects.create(
                    title=g['title'],
                    description=g['description'],
                    category=g['category'],
                    difficulty=g['difficulty'],
                    language=g['language'],
                    instructions=g['instructions'],
                    code_template=g['code_template'],
                    solution=g['solution'],
                    hints=g['hints'],
                    points_reward=g['points_reward'],
                    time_limit=g['time_limit'],
                    is_active=True,
                    created_by=admin,
                )
                added += 1
                self.stdout.write(self.style.SUCCESS(f'  Qoshildi: {g["title"]}'))
            else:
                self.stdout.write(f'  Mavjud: {g["title"]}')

        self.stdout.write(self.style.SUCCESS(f'\nJami {added} ta yangi oyin qoshildi!'))
        self.stdout.write(self.style.SUCCESS(f'Kategoriyalar: Python, JavaScript, HTML/CSS, Mantiq'))
