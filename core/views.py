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

def player_data(request):
    # #former teams using player ids , which can apply(ids) when looking up players
    # former_teams_url=f"https://www.thesportsdb.com/api/v1/json/123/lookupformerteams.php?id=34146370"
    milestones="https://www.thesportsdb.com/api/v1/json/123/lookupmilestones.php?id=34161397"
    statistics="https://www.thesportsdb.com/api/v1/json/123/lookupplayerstats.php?id=34146304"
    team_players="https://www.thesportsdb.com/api/v1/json/123/lookup_all_players.php?id=133604"

    # handling the search player data
    if request.method == 'POST':

        player_name = request.POST.get('player_search', '').strip().title()

        if not player_name:
            return render(request, 'index.html', {
                'error': 'Please enter a player name.'
            })

        url ='https://www.thesportsdb.com/api/v1/json/123/searchplayers.php'

        player_response = requests.get(
            url,
            params={'p': player_name},
            timeout=10
        )

        player_response.raise_for_status()
        player_data = player_response.json()

        # print(player_data)
        players = player_data.get('player')
        general_info = players[0]

        to_use_id=general_info.get('idPlayer')

        # getting a players former teams 
        former_teams=[]

        former_teams_url=f"https://www.thesportsdb.com/api/v1/json/123/lookupformerteams.php?id={to_use_id}"
        teams_request=requests.get(former_teams_url)
        teams_data=teams_request.json().get('formerteams') or []

        # print(teams_data)
            


        if not players:
            return render(request, 'index.html', {
                'error': 'Player not found.'
            })

        
        player, created = Player.objects.update_or_create(
            player_id=general_info.get('idPlayer'),

            defaults={
                'name': general_info.get('strPlayer') or '',
                'nationality': general_info.get('strNationality') or '',
                'photo': general_info.get('strCutout') or '',
            }
            
        )

        # creating or updating teams
        for team_data in teams_data:

            if not team_data.get('idFormerTeam') or not team_data.get('strFormerTeam'):
                continue

            team, created = Team.objects.get_or_create(
                team_id=team_data['idFormerTeam'],
                defaults={
                    'name': team_data['strFormerTeam'],
                    'crest': team_data.get('strBadge') or ''
                }
            )

        player.teams_played.add(team)

        message = 'Player added successfully!' if created else 'Player information updated!'

        return render(request, 'index.html', {
            'player': player,
            'message': message
        })

    return render(request, 'index.html')


def register(request):
    return render(request,'register.html')

def login(request):
    return render(request,'login.html')

def profile(request):
    return render(request,'profile.html')

def logout(request):
    return render(request,'logout.html')


def about(request):
    return render(request,'about.html')

def faq(request):
    return render(request,'faq.html')