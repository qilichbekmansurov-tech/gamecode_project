@echo off
echo ========================================
echo    GameCode Loyihasi - Django Server
echo ========================================
cd /d "%~dp0"
python manage.py runserver 0.0.0.0:8000
pause
