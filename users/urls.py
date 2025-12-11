from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.registerUser, name='register'),
    path('login/', views.loginUser, name='login'),
    path('logout/', views.logoutUser, name='logout'),
    
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/complete/', views.completeProfile, name='complete_profile'),
    path('profile/', views.profile, name='profile'),
    
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('userPoints/', views.userPoints, name='get_user_points'),
]
