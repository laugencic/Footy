from django.shortcuts import render
from core.models import Player,Team
import random

# these will be where the user interactions are handled 
def randomizer(request):
    players=Player.objects.all()

    # converts the list of all players and selects one at ranmdom
    if players.exists():
        player=random.choice(list(players))

    else:
        player=None
        print('No player found')

    return render(request,'players.html',{'player':player})


def points_logic(request):
    # calculate how each point is awarded
    pass

def rankings(request):
    # calculate the global rankings
    pass


def players(request):
    if request.method=='POST':
        answer=request.POST.get('answer')

    return render(request,'players.html')

def teams(request):
    if request.method=='POST':
        answer=request.POST.get('answer')
    return render(request,'teams.html')
