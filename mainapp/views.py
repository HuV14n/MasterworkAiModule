from django.shortcuts import render, redirect
from apps.character.models import Character
from mainapp.models import NewsItem
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth import views as auth_views
from mainapp.forms import *

# Create your views here.

def homepage(request):
    user = request.user;
    recentNews = NewsItem.objects.all().order_by('Date')[:10]

    characters = []
    if user.is_authenticated:
        characters = Character.objects.filter(user=user)
    
    context = {
        'user': user,
        'characters': characters,
        'recentNews': recentNews,
    }
        
    return render(request, 'mainapp/index.html', context)


def auth_view(request):
    return render(request, 'mainapp/login.html')

def signup_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.refresh_from_db()  
            # load the profile instance created by the signal
            user.save()
            raw_password = form.cleaned_data.get('password1')

            # login user after signing up
            user = authenticate(username=user.username, password=raw_password)
            login(request, user)

            # redirect user to home page
            return redirect('homepage')
    else:
        form = UserRegisterForm()
    
    return render(request, 'mainapp/register.html', {'form': form})

    
