#!/bin/bash
echo "======================================"
echo "  GameCode - Setup Script"
echo "======================================"

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Running migrations..."
python manage.py makemigrations accounts
python manage.py makemigrations courses
python manage.py makemigrations challenges
python manage.py makemigrations quizzes
python manage.py makemigrations gamification
python manage.py makemigrations classroom
python manage.py makemigrations notifications
python manage.py migrate

echo "Loading demo data..."
python manage.py seed_data

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "======================================"
echo "  Setup Complete!"
echo ""
echo "  Run: python manage.py runserver"
echo "  Open: http://127.0.0.1:8000"
echo ""
echo "  Credentials:"
echo "  admin / admin123"
echo "  teacher / teacher123"
echo "  student1 / student123"
echo "======================================"
