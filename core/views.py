from django.shortcuts import render
import requests
import time 
import random
import json
from django.http import JsonResponse
from django.shortcuts import render
from .models import Player

from .models import Player,Team

# admin section (to add functionality later)

def home(request):
    return render(request,'home.html')

def players(request):
    players=Player.objects.all()

    # converts the list of all players and selects one at ranmdom
    if players.exists():
        player=random.choice(list(players))

    else:
        player=None
        print('No player found')

    return render(request,'players.html',{'player':player})

def teams(request):
    teams=Team.objects.all()
    
    if teams.exists():
        team=random.choice(list(teams))

    else:
        team=None
        print('No team found')

    return render(request,'teams.html',{'team':team})

def points_logic(request):
    # calculate how each point is awarded
    pass

def rankings(request):
    # calculate the global rankings
    pass

def about(request):
    return render(request,'about.html')

def faq(request):
    return render(request,'faq.html')