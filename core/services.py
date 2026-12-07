# this populates the db
import requests
import json
import time
from django.shortcuts import render
# from core.models import Player,Team

# urls to use 
milestones="https://www.thesportsdb.com/api/v1/json/123/lookupmilestones.php?id=34161397"
statistics="https://www.thesportsdb.com/api/v1/json/123/lookupplayerstats.php?id=34146304"
team_players="https://www.thesportsdb.com/api/v1/json/123/lookup_all_players.php?id=133604"
former_teams_url=f"https://www.thesportsdb.com/api/v1/json/123/lookupformerteams.php?id=34146370"

# getting all major leagues
base_url = "https://www.thesportsdb.com/api/v1/json/123/all_leagues.php"
response=requests.get(base_url).json()['leagues']


all_leagues=[]
for league in response:
    all_leagues.append({
        "league_id":league["idLeague"],
        "league_name":league["strLeague"]
    })

need=all_leagues[2]

print("Need:",need)
# getting all the teams from the above leagues
league_teams="https://www.thesportsdb.com/api/v1/json/123/lookup_all_teams.php"
all_teams = []

r = requests.get(
    league_teams,
    params={"id": need["league_id"]},
)
time.sleep(3)
r.raise_for_status()
teams = r.json().get("teams") or []
for team in teams:
    print(team['strTeam'])

# for team in all_teams:
#     for key,value in team.items():
#         if key=='team_name':
#             print(value)

def current_players():
    pass
    
def old_players():
    pass

# def player_data(request):

#     # handling the search player data
#     if request.method == 'POST':

#         player_name = request.POST.get('player_search', '').strip().title()

#         if not player_name:
#             return render(request, 'index.html', {
#                 'error': 'Please enter a player name.'
#             })

#         url ='https://www.thesportsdb.com/api/v1/json/123/searchplayers.php'

#         player_response = requests.get(
#             url,
#             params={'p': player_name},
#             timeout=10
#         )

#         player_response.raise_for_status()
#         player_data = player_response.json()

#         # print(player_data)
#         players = player_data.get('player')
#         general_info = players[0]

#         to_use_id=general_info.get('idPlayer')

#         # getting a players former teams 
#         former_teams=[]

#         former_teams_url=f"https://www.thesportsdb.com/api/v1/json/123/lookupformerteams.php?id={to_use_id}"
#         teams_request=requests.get(former_teams_url)
#         teams_data=teams_request.json().get('formerteams') or []

#         # print(teams_data)
            


#         if not players:
#             return render(request, 'index.html', {
#                 'error': 'Player not found.'
#             })

        
#         player, created = Player.objects.update_or_create(
#             player_id=general_info.get('idPlayer'),

#             defaults={
#                 'name': general_info.get('strPlayer') or '',
#                 'nationality': general_info.get('strNationality') or '',
#                 'photo': general_info.get('strCutout') or '',
#             }
            
#         )

#         # creating or updating teams
#         for team_data in teams_data:

#             if not team_data.get('idFormerTeam') or not team_data.get('strFormerTeam'):
#                 continue

#             team, created = Team.objects.get_or_create(
#                 team_id=team_data['idFormerTeam'],
#                 defaults={
#                     'name': team_data['strFormerTeam'],
#                     'crest': team_data.get('strBadge') or ''
#                 }
#             )

#         player.teams_played.add(team)

#         message = 'Player added successfully!' if created else 'Player information updated!'

#         return render(request, 'index.html', {
#             'player': player,
#             'message': message
#         })

#     return render(request, 'index.html')


