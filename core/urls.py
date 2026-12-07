from django.urls import path
from . import views,services

urlpatterns=[
    path('',views.home,name="home"),
    path('add_player/',services.player_data,name="index"),
    path('players/',views.randomizer,name='players'),
    path('teams/',views.teams,name='teams'),
    path('about/',views.about,name='about'),
    path('faq/',views.faq,name='faq')
]
