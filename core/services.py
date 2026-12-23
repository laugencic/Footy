import requests
import time
from django.db.models import Count
from core.models import Team, Player
from decouple import config

# ---------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------
API_KEY = config("football")
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}

LEAGUE_IDS = [39, 140, 135, 78, 61]   # PL, La Liga, Serie A, Bundesliga, Ligue 1
SEASON = 2024

ABORT_ON_DAILY_CAP = True
FORMER_TEAMS_BUDGET = 20


# ---------------------------------------------------------------
# Low-level HTTP helper
# ---------------------------------------------------------------
class DailyCapReached(Exception):
    pass


def _get(url, params, retries=2):
    for attempt in range(retries):
        try:
            resp = requests.get(url, headers=HEADERS, params=params, timeout=15)
        except (requests.exceptions.ConnectionError,
                requests.exceptions.Timeout) as e:
            print(f"  network error ({e.__class__.__name__}), "
                  f"attempt {attempt + 1}/{retries}, retrying...")
            time.sleep(10 * (attempt + 1))
            continue

        if resp.status_code == 429:
            remaining = resp.headers.get("x-ratelimit-requests-remaining")
            if ABORT_ON_DAILY_CAP and remaining == "0":
                print("  DAILY QUOTA EXHAUSTED — aborting run")
                raise DailyCapReached()
            print(f"  429, attempt {attempt + 1}/{retries}, backing off...")
            time.sleep(30 * (attempt + 1))
            continue

        resp.raise_for_status()
        return resp.json()

    print(f"  giving up after {retries} attempts: {url}")
    return None


# ---------------------------------------------------------------
# Teams
# ---------------------------------------------------------------
def fetch_teams_for_league(league_id, season):
    data = _get(f"{BASE_URL}/teams", {"league": league_id, "season": season})
    if not data:
        return []
    return [item["team"] for item in data.get("response", [])]


# ---------------------------------------------------------------
# Current squads
# ---------------------------------------------------------------
def fetch_squad_for_team(team_api_id):
    data = _get(f"{BASE_URL}/players/squads", {"team": team_api_id})
    if not data:
        return []
    response = data.get("response", [])
    if response and response[0].get("players"):
        return response[0]["players"]
    return []


# ---------------------------------------------------------------
# Former teams (via /transfers)
# ---------------------------------------------------------------
def fetch_transfers_for_player(player_api_id):
    data = _get(f"{BASE_URL}/transfers", {"player": player_api_id})
    if not data:
        return []
    return data.get("response", [])


def enrich_former_teams(player, budget_remaining):
    linked = 0
    transfers = fetch_transfers_for_player(player.player_id)
    time.sleep(6)

    for tr in transfers:
        for side in ("team_out", "team_in"):
            tinfo = tr.get(side) or {}
            tid = tinfo.get("id")
            if not tid:
                continue
            team = Team.objects.filter(team_id=str(tid)).first()
            if not team:
                continue
            if not player.teams_played.filter(pk=team.pk).exists():
                player.teams_played.add(team)
                linked += 1

    return linked, budget_remaining - 1


def enrich_former_teams_for_players(players=None, budget=FORMER_TEAMS_BUDGET):
    if players is None:
        players = (
            Player.objects.annotate(n=Count("teams_played"))
            .filter(n__lte=1)
            .order_by("?")[:budget]
        )

    total_linked = 0
    remaining = budget
    for player in players:
        if remaining <= 0:
            print(f"  former-teams budget exhausted ({budget})")
            break
        try:
            linked, remaining = enrich_former_teams(player, remaining)
        except DailyCapReached:
            raise
        except requests.exceptions.RequestException as e:
            print(f"  transfer fetch failed for {player.name}: {e}")
            continue
        total_linked += linked
        print(f"  {player.name}: +{linked} former teams")

    print(f"Former-teams enrichment done: {total_linked} new links.")
    return total_linked


# ---------------------------------------------------------------
# Per-league processing
# ---------------------------------------------------------------
def process_league(league_id, season=SEASON):
    print(f"\n=== Processing league {league_id} ===")

    teams_data = fetch_teams_for_league(league_id, season)
    teams_created = 0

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
            teams_created += 1

    time.sleep(6)

    league_team_ids = [str(t["id"]) for t in teams_data]
    teams_needing_players = Team.objects.filter(
        team_id__in=league_team_ids
    ).annotate(
        player_count=Count("former_teams")
    ).filter(player_count=0)

    players_created = 0
    links_added = 0

    for team in teams_needing_players:
        print(f"  Fetching squad for {team.name}...")
        try:
            squad = fetch_squad_for_team(team.team_id)
        except DailyCapReached:
            raise
        except requests.exceptions.RequestException as e:
            print(f"    Failed ({e.__class__.__name__}), skipping.")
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
                players_created += 1

            if not obj.teams_played.filter(pk=team.pk).exists():
                obj.teams_played.add(team)
                links_added += 1

        time.sleep(6)

    print(f"League {league_id} done: {teams_created} teams, "
          f"{players_created} players, {links_added} links")
    return teams_created, players_created, links_added


def run_all(include_former=True):
    try:
        for league_id in LEAGUE_IDS:
            process_league(league_id)

        if include_former:
            enrich_former_teams_for_players()
    except DailyCapReached:
        print("Stopped early: daily API quota reached. Resume tomorrow.")