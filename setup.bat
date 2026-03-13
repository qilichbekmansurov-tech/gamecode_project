@echo off
echo ========================================
echo    GameCode - Birinchi Marta Sozlash
echo ========================================
cd /d "%~dp0"
pip install django pillow requests
python manage.py migrate
python manage.py shell -c "from accounts.models import CustomUser; u=CustomUser.objects.create_superuser('admin','','admin123') if not CustomUser.objects.filter(username='admin').exists() else None; u.role='admin'; u.save() if u else None; print('Admin: admin/admin123')"
echo.
echo Sozlash tugallandi!
echo Server ishga tushirish uchun: run.bat
pause
