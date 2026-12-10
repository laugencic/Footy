from django.shortcuts import render,redirect
from .models import Profile
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required

# these will be where the user interactions are handled 


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username').strip()
        password = request.POST.get('password').strip()
        email    = request.POST.get('email')

        if not (username and password and email):
            return render(request, 'register.html', {'error': 'All fields required'})

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username taken'})
        
        if User.objects.filter(email=email).exists():
            return render(request, 'register.html', {'error': 'Email already registered.'})

        user = User.objects.create_user(username=username, password=password, email=email)
        Profile.objects.create(user=user)   # if you keep a separate Profile model
        return redirect('profile')

    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            messages.error(request, 'Username and password are required.')
            return render(request, 'login.html')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('profile')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')

@login_required
def profile(request):
    profile=request.user.profile
    return render(request,'profile.html',{'profile':profile})

def logout(request):
    return render(request,'logout.html')