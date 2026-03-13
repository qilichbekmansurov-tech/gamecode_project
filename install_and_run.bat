@echo off
echo =============================================
echo  GameCode — Paketlarni o'rnatish va migrate
echo =============================================
cd /d C:\Users\user\Desktop\gamecode_project

echo.
echo [1] Kerakli paketlarni o'rnatish...
pip install django-crispy-forms==2.1
pip install crispy-bootstrap5==0.7
pip install django-cors-headers==4.3.1
pip install whitenoise==6.6.0
pip install python-decouple==3.8
pip install Pillow==10.2.0
pip install djangorestframework==3.14.0

echo.
echo [2] Barcha paketlar o'rnatildi. Migratsiya...
python manage.py migrate

echo.
echo [3] Server ishga tushirilmoqda...
python manage.py runserver

pause
