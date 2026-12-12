import requests
import time
from core.models import Team, Player
from decouple import config

# 1. Configuration
API_KEY =config('football')   # replace with your real key
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}

# Major league IDs: Premier League, La Liga, Serie A, Bundesliga, Ligue 1
LEAGUE_IDS = [39, 140, 135, 78, 61]
SEASON = 2024


def _get(url, params):
    """
    GET with one 429 backoff retry. Returns parsed JSON dict, or None on failure.
    The free key rate-limits around ~10 req/min, so 429s are expected.
    """
    for attempt in range(2):
        resp = requests.get(url, headers=HEADERS, params=params, timeout=15)
        if resp.status_code == 429 and attempt == 0:
            print("  429 — backing off 30s")
            time.sleep(30)
            continue
        resp.raise_for_status()
        return resp.json()
    return None


def fetch_teams_for_league(league_id, season):
    """Return the list of team dicts for one league/season."""
    data = _get(f"{BASE_URL}/teams", {"league": league_id, "season": season})
    if not data:
        return []
    return [item["team"] for item in data.get("response", [])]


def populate_teams():
    """Upsert every team from every configured league. Returns all Team rows."""
    created_count = 0

    for league_id in LEAGUE_IDS:
        print(f"Fetching teams for league {league_id}...")
        teams_data = fetch_teams_for_league(league_id, SEASON)

        for team_info in teams_data:
            _, created = Team.objects.update_or_create(
                team_id=str(team_info["id"]),
                defaults={
                    "name":         team_info.get("name") or "",
                    "crest":        team_info.get("logo") or "",
                    "country":      team_info.get("country") or "",
                    "founded_year": str(team_info.get("founded") or ""),
                    "stadium":      (team_info.get("venue") or {}).get("name") or "",
                    "nickname":     "",
                },
            )
            if created:
                created_count += 1

        time.sleep(6)   # 6s between league calls to stay under the free limit

    print(f"Team population completed, {created_count} new teams created.")
    return Team.objects.all()


def fetch_squad_for_team(team_api_id):
    """Return the list of player dicts for one team's current squad."""
    data = _get(f"{BASE_URL}/players/squads", {"team": team_api_id})
    if not data:
        return []
    response = data.get("response", [])
    if response and response[0].get("players"):
        return response[0]["players"]
    return []


def populate_players_and_link(teams):
    """Upsert each squad's players and link them to the team via teams_played."""
    player_created = 0
    linked_count = 0

    for team in teams:
        print(f"Fetching squad for {team.name} (API ID: {team.team_id})...")
        try:
            squad = fetch_squad_for_team(team.team_id)
        except requests.HTTPError as e:
            print(f"  Request failed: {e}, skipping.")
            continue

        for p in squad:
            obj, created = Player.objects.update_or_create(
                player_id=str(p["id"]),
                defaults={
                    "name":  p.get("name") or "",
                    "photo": p.get("photo") or "",
                },
            )
            if created:
                player_created += 1

            # Forward M2M is teams_played on Player.
            # add() is idempotent; the exists() check is only for counting.
            if not obj.teams_played.filter(pk=team.pk).exists():
                obj.teams_played.add(team)
                linked_count += 1

        time.sleep(6)   # 6s between squad calls

    print(
        f"Player population completed: "
        f"{player_created} new players created, "
        f"{linked_count} team associations added."
    )