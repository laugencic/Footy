from django.urls import path
from . import views

urlpatterns=[
    path('',views.home,name="home"),
    path('players/',views.players,name='players'),
    path('teams/',views.teams,name='teams'),
    path('about/',views.about,name='about'),
    path('faq/',views.faq,name='faq')
]
