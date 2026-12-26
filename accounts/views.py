import secrets
from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .models import User, EmailCode
from .forms import ProfileForm


def send_code(user, purpose):
    EmailCode.objects.filter(user=user, purpose=purpose).delete()
    code = str(secrets.randbelow(900000) + 100000)
    EmailCode.objects.create(user=user, code=code, purpose=purpose)
    send_mail('Код AcademyOS', f'Ваш код: {code}', None, [user.email])


def register(request):
    error = ''

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if User.objects.filter(username=username).exists():
            error = 'Такой логин уже занят'
        elif User.objects.filter(email__iexact=email).exists():
            error = 'Такая почта уже зарегистрирована'
        elif password != password2:
            error = 'Пароли не совпадают'
        elif len(password) < 8:
            error = 'Пароль должен быть не короче 8 символов'
        elif password.isdigit():
            error = 'Пароль не может быть только из цифр'
        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_active=False,
            )
            send_code(user, 'verify')
            return redirect('verify-code', user.pk)

    return render(request, 'accounts/register.html', {'error': error})


def verify_code(request, pk):
    user = get_object_or_404(User, pk=pk)
    error = ''

    if request.method == 'POST':
        code = request.POST.get('code')
        found = EmailCode.objects.filter(user=user, purpose='verify', code=code).exists()

        if found:
            user.is_active = True
            user.save()
            login(request, user)
            return redirect('home')
        else:
            error = 'Неверный код'

    return render(request, 'accounts/verify_code.html', {'person': user, 'error': error})


def resend_code(request, pk):
    user = get_object_or_404(User, pk=pk)
    send_code(user, 'verify')
    return redirect('verify-code', user.pk)


def login_view(request):
    error = ''

    if request.method == 'POST':
        login_text = request.POST.get('login')
        password = request.POST.get('password')
        user = authenticate(request, username=login_text, password=password)

        if user:
            login(request, user)
            return redirect('home')
        else:
            error = 'Неверная почта/логин или пароль'

    return render(request, 'accounts/login.html', {'error': error})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')


@login_required
def profile(request):
    return render(request, 'accounts/profile.html')


@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'accounts/profile_edit.html', {'form': form})
