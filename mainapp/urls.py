from django.urls import path
from mainapp.views import *
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', homepage, name="homepage"),
    path('authorization/', auth_view, name="authorization"),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', signup_view, name='register')
]