from django.urls import path
from . import views

urlpatterns=[
    path('players/',views.randomizer,name='players'),
    path('teams/',views.teams,name='teams')
]