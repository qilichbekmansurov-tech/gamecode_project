import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.courses.models import Course, Lesson, Category, CourseEnrollment
from apps.challenges.models import Challenge, MiniGame
from apps.quizzes.models import Quiz, Question, Choice
from apps.gamification.models import Badge
from apps.notifications.models import Notification

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with demo data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        # Badges
        badges_data = [
            {'name': 'First Steps', 'description': 'Complete your first lesson', 'icon': 'bi-star', 'category': 'learning', 'color': 'bronze', 'condition_key': 'lessons_completed', 'condition_value': 1, 'xp_reward': 150},
            {'name': 'Scholar', 'description': 'Complete 10 lessons', 'icon': 'bi-book', 'category': 'learning', 'color': 'silver', 'condition_key': 'lessons_completed', 'condition_value': 10, 'xp_reward': 150},
            {'name': 'Code Warrior', 'description': 'Solve your first challenge', 'icon': 'bi-code-slash', 'category': 'challenge', 'color': 'gold', 'condition_key': 'challenges_solved', 'condition_value': 1, 'xp_reward': 150},
            {'name': 'Bug Hunter', 'description': 'Solve 5 challenges', 'icon': 'bi-bug', 'category': 'challenge', 'color': 'gold', 'condition_key': 'challenges_solved', 'condition_value': 5, 'xp_reward': 150},
            {'name': 'Streak Master', 'description': 'Login 7 days in a row', 'icon': 'bi-fire', 'category': 'streak', 'color': 'orange', 'condition_key': 'streak_days', 'condition_value': 7, 'xp_reward': 150},
            {'name': 'Quiz Ace', 'description': 'Pass 5 quizzes', 'icon': 'bi-patch-check', 'category': 'quiz', 'color': 'blue', 'condition_key': 'quizzes_passed', 'condition_value': 5, 'xp_reward': 150},
            {'name': 'XP Hunter', 'description': 'Earn 1000 XP total', 'icon': 'bi-lightning', 'category': 'special', 'color': 'purple', 'condition_key': 'xp_total', 'condition_value': 1000, 'xp_reward': 150},
        ]
        for bd in badges_data:
            Badge.objects.get_or_create(name=bd['name'], defaults=bd)
        self.stdout.write(self.style.SUCCESS(f'  Created {len(badges_data)} badges'))

        # Category
        cat_py, _ = Category.objects.get_or_create(name='Python', defaults={'icon': 'bi-filetype-py', 'color': 'warning'})
        cat_js, _ = Category.objects.get_or_create(name='JavaScript', defaults={'icon': 'bi-filetype-js', 'color': 'info'})
        cat_web, _ = Category.objects.get_or_create(name='Web Dev', defaults={'icon': 'bi-globe', 'color': 'success'})

        # Teacher user
        teacher, _ = User.objects.get_or_create(username='teacher', defaults={
            'email': 'teacher@gamecode.com', 'role': 'teacher',
            'first_name': 'Demo', 'last_name': 'Teacher'
        })
        teacher.set_password('teacher123')
        teacher.save()

        # Admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@gamecode.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('  Created admin user (admin/admin123)'))

        # Courses
        courses_data = [
            {
                'title': 'Python Fundamentals',
                'slug': 'python-fundamentals',
                'description': 'Learn Python from scratch. Variables, loops, functions and more.',
                'category': cat_py, 'language': 'python', 'difficulty': 'beginner',
                'teacher': teacher, 'is_published': True,
            },
            {
                'title': 'JavaScript Basics',
                'slug': 'javascript-basics',
                'description': 'Master JavaScript fundamentals for web development.',
                'category': cat_js, 'language': 'javascript', 'difficulty': 'beginner',
                'teacher': teacher, 'is_published': True,
            },
            {
                'title': 'Python Advanced',
                'slug': 'python-advanced',
                'description': 'OOP, decorators, generators, and advanced Python patterns.',
                'category': cat_py, 'language': 'python', 'difficulty': 'advanced',
                'teacher': teacher, 'is_published': True,
            },
        ]

        for i, cd in enumerate(courses_data):
            course, _ = Course.objects.get_or_create(slug=cd['slug'], defaults=cd)
            self.stdout.write(f'  Course: {course.title}')

            # Lessons for each course
            lesson_topics = [
                ('Introduction & Setup', 'Welcome to the course! In this lesson we cover installation and setup.\n\n## Installation\nDownload Python from python.org...\n\n## Hello World\n```python\nprint("Hello, World!")\n```'),
                ('Variables & Data Types', '## Variables\nVariables store data:\n```python\nx = 5\nname = "Alice"\n```\n\n## Data Types\n- int, float, str, bool, list, dict...'),
                ('Control Flow', '## If Statements\n```python\nif x > 0:\n    print("positive")\n```\n\n## Loops\nfor, while loops explained...'),
                ('Functions', '## Defining Functions\n```python\ndef greet(name):\n    return f"Hello {name}"\n```'),
            ]

            for j, (title, theory) in enumerate(lesson_topics):
                lesson_slug = f'lesson-{j+1}-{i+1}'
                lesson, _ = Lesson.objects.get_or_create(
                    course=course, slug=lesson_slug,
                    defaults={'title': title, 'theory': theory, 'order': j+1, 'xp_reward': 50, 'is_free': j == 0}
                )

                # Quiz for each lesson
                if not hasattr(lesson, 'quiz'):
                    try:
                        quiz = Quiz.objects.create(
                            lesson=lesson,
                            title=f'Quiz: {title}',
                            time_limit=180,
                            passing_score=70,
                            xp_reward=30,
                        )
                        q1 = Question.objects.create(quiz=quiz, text=f'What is the main topic of "{title}"?', order=1)
                        Choice.objects.create(question=q1, text='Variables', is_correct=True, order=1)
                        Choice.objects.create(question=q1, text='Networking', is_correct=False, order=2)
                        Choice.objects.create(question=q1, text='Databases', is_correct=False, order=3)
                        Choice.objects.create(question=q1, text='Machine Learning', is_correct=False, order=4)

                        q2 = Question.objects.create(quiz=quiz, text='Which syntax is correct in Python?', order=2, explanation='Python uses indentation for blocks.')
                        Choice.objects.create(question=q2, text='print("hello")', is_correct=True, order=1)
                        Choice.objects.create(question=q2, text='print{"hello"}', is_correct=False, order=2)
                        Choice.objects.create(question=q2, text='echo "hello"', is_correct=False, order=3)
                        Choice.objects.create(question=q2, text='console.log("hello")', is_correct=False, order=4)
                    except Exception:
                        pass

        # Challenges
        challenges_data = [
            {
                'title': 'Hello World',
                'description': 'Write a function called `solution` that returns the string "Hello, World!".',
                'language': 'python', 'difficulty': 'easy',
                'starter_code': 'def solution():\n    # Your code here\n    pass',
                'test_cases': [{'input': '', 'expected': 'Hello, World!'}],
                'xp_reward': 100,
                'hints': 'Use the return statement to return a string.',
            },
            {
                'title': 'Sum of Two Numbers',
                'description': 'Write a function `solution(a, b)` that returns the sum of two numbers.',
                'language': 'python', 'difficulty': 'easy',
                'starter_code': 'def solution(a, b):\n    pass',
                'test_cases': [{'input': '2, 3', 'expected': '5'}, {'input': '10, 20', 'expected': '30'}],
                'xp_reward': 100,
                'hints': 'Use the + operator.',
            },
            {
                'title': 'Reverse a String',
                'description': 'Write `solution(s)` that returns the reversed string.',
                'language': 'python', 'difficulty': 'easy',
                'starter_code': 'def solution(s):\n    pass',
                'test_cases': [{'input': '"hello"', 'expected': '"olleh"'}, {'input': '"python"', 'expected': '"nohtyp"'}],
                'xp_reward': 100,
                'hints': 'Python strings support slicing: s[::-1]',
            },
            {
                'title': 'FizzBuzz',
                'description': 'Write `solution(n)` that returns "Fizz" if divisible by 3, "Buzz" if by 5, "FizzBuzz" if both, else the number as string.',
                'language': 'python', 'difficulty': 'medium',
                'starter_code': 'def solution(n):\n    pass',
                'test_cases': [{'input': '3', 'expected': '"Fizz"'}, {'input': '5', 'expected': '"Buzz"'}, {'input': '15', 'expected': '"FizzBuzz"'}],
                'xp_reward': 100,
                'hints': 'Use the modulo operator %',
            },
            {
                'title': 'Palindrome Check',
                'description': 'Write `solution(s)` that returns True if string is a palindrome.',
                'language': 'python', 'difficulty': 'medium',
                'starter_code': 'def solution(s):\n    pass',
                'test_cases': [{'input': '"racecar"', 'expected': 'True'}, {'input': '"hello"', 'expected': 'False'}],
                'xp_reward': 100,
                'hints': 'Compare string with its reverse.',
            },
        ]

        for cd in challenges_data:
            Challenge.objects.get_or_create(title=cd['title'], defaults=cd)
        self.stdout.write(self.style.SUCCESS(f'  Created {len(challenges_data)} challenges'))

        # Mini Games
        MiniGame.objects.get_or_create(
            title='Python Code Puzzle',
            defaults={
                'game_type': 'puzzle',
                'description': 'Arrange the code blocks in the correct order to build a working Python function.',
                'content': {'blocks': ['def greet(name):', '    return greeting', '    greeting = "Hello, " + name'], 'correct_order': [0, 2, 1]},
                'xp_reward': 50, 'time_limit': 120,
            }
        )
        MiniGame.objects.get_or_create(
            title='Debug the Code',
            defaults={
                'game_type': 'debug',
                'description': 'Find and fix the bug in this Python code.',
                'content': {'buggy_code': 'def add(a, b):\n    return a - b  # Bug here!', 'fixed_code': 'def add(a, b):\n    return a + b', 'hint': 'Check the operator'},
                'xp_reward': 50, 'time_limit': 90,
            }
        )
        MiniGame.objects.get_or_create(
            title='Speed Typing: Python',
            defaults={
                'game_type': 'typing',
                'description': 'Type this Python code as fast as possible!',
                'content': {'text': 'for i in range(10):\n    print(f"Number: {i}")'},
                'xp_reward': 50, 'time_limit': 60,
            }
        )

        # Demo students
        for i in range(1, 6):
            student, _ = User.objects.get_or_create(
                username=f'student{i}',
                defaults={
                    'email': f'student{i}@gamecode.com',
                    'role': 'student',
                    'first_name': f'Student',
                    'last_name': f'#{i}',
                    'xp': random.randint(100, 2000),
                    'streak_days': random.randint(0, 15),
                }
            )
            student.set_password('student123')
            student.update_level()
            student.save()

        self.stdout.write(self.style.SUCCESS('\n✅ Database seeded successfully!'))
        self.stdout.write('\n📋 Login credentials:')
        self.stdout.write('  admin / admin123  (superuser)')
        self.stdout.write('  teacher / teacher123  (teacher)')
        self.stdout.write('  student1 / student123  (student)')
