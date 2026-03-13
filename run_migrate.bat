@echo off
echo =============================================
echo  GameCode — Migration va Ishga tushirish
echo =============================================
cd /d C:\Users\user\Desktop\gamecode_project

echo.
echo [1] Migratsiyalarni yaratish...
python manage.py makemigrations challenges --name gamescore_model

echo.
echo [2] Migratsiyalarni qo'llash...
python manage.py migrate

echo.
echo [3] Server ishga tushirilmoqda...
python manage.py runserver

pause
