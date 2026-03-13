from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CustomUser
from .forms import StudentRegistrationForm

def select_login(request):
    if request.user.is_authenticated:
        if request.user.is_admin_user():
            return redirect('admin_dashboard')
        return redirect('student_dashboard')
    return render(request, 'accounts/select_login.html')

def admin_login(request):
    if request.user.is_authenticated and request.user.is_admin_user():
        return redirect('admin_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and user.is_admin_user():
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Noto\'g\'ri ma\'lumotlar yoki admin huquqi yo\'q!')
    
    return render(request, 'accounts/admin_login.html')

def student_login(request):
    if request.user.is_authenticated and request.user.is_student():
        return redirect('student_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user and user.is_student():
            login(request, user)
            return redirect('student_dashboard')
        else:
            messages.error(request, 'Noto\'g\'ri foydalanuvchi nomi yoki parol!')
    
    return render(request, 'accounts/student_login.html')

def student_register(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'student'
            user.save()
            login(request, user)
            messages.success(request, 'Muvaffaqiyatli ro\'yxatdan o\'tdingiz!')
            return redirect('student_dashboard')
    else:
        form = StudentRegistrationForm()
    return render(request, 'accounts/student_register.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('select_login')

@login_required
def profile(request):
    return render(request, 'accounts/profile.html', {'user': request.user})
