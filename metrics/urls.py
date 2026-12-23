from django.urls import path
from . import views

urlpatterns=[
    path('',views.home,name="home"),
    path('register/',views.register,name='register'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_user,name='logout'),
    path('profile/',views.profile,name='profile'),
    path('players/',views.players,name='players'),
    path('teams/',views.teams,name='teams'),

]