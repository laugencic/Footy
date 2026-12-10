# this populates the db
import requests
import json
import time
from django.shortcuts import render
from core.models import Player,Team

# urls to use 
milestones="https://www.thesportsdb.com/api/v1/json/123/lookupmilestones.php?id=34161397"
statistics="https://www.thesportsdb.com/api/v1/json/123/lookupplayerstats.php?id=34146304"
team_players="https://www.thesportsdb.com/api/v1/json/123/lookup_all_players.php?id=133604"
former_teams_url=f"https://www.thesportsdb.com/api/v1/json/123/lookupformerteams.php?id=34146370"

# getting all major leagues
base_url = "https://www.thesportsdb.com/api/v1/json/123/all_leagues.php"
response=requests.get(base_url).json()['leagues']

# print(response)

all_leagues=[]
for league in response:
    all_leagues.append({
        "league_id":league["idLeague"],
        "league_name":league["strLeague"]
    })

# print(all_leagues)

# getting all the teams from the above leagues
league_teams=f"https://www.thesportsdb.com/api/v1/json/123/lookup_all_teams.php?id=4328"
idk="https://www.thesportsdb.com/api/v1/json/123/search_all_teams.php?l=Scottish_Premier_League"



# updates the team model

data = requests.get(idk).json().get('teams') or []

created = updated = 0
for info in data:
        obj, was_created = Team.objects.update_or_create(
            team_id=info['idTeam'],
            defaults={
                'name':         info.get('strTeam') or '',
                'crest':        info.get('strBadge') or '',
                'founded_year': info.get('intFormedYear') or '',
                'stadium':      info.get('strStadium') or '',
                'country':      info.get('strCountry') or '',
                'nickname':     info.get('strKeywords') or '',
            },
        )
        if was_created:
            created += 1
        else:
            updated += 1

print(f"Created {created}, updated {updated}, total in payload {len(data)}")