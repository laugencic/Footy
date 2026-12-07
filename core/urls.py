from django.urls import path
from . import views,services

urlpatterns=[
    path('',services.player_data,name="index"),
    path('register/',views.register,name='register'),
    path('login/',views.register,name='login'),
    path('logout/',views.logout,name='logout'),
    path('profile/',views.profile,name='profile'),
    path('about/',views.about,name='about'),
    path('faq/',views.faq,name='faq')
]