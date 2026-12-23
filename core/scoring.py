
import re
from django.db import transaction
from django.db.models import F
from metrics.models import Profile
from .models import ScoreEvent

DIFFICULTY_MULTIPLIERS = {
    "easy": 1.0, "medium": 1.2, "hard": 1.4, "expert": 1.6,
}

def normalise_answer(value):
    return re.sub(r"[^\w]", "", str(value)).casefold()

def calculate_points(base_points, difficulty="medium"):
    return round(base_points * DIFFICULTY_MULTIPLIERS.get(difficulty, 1.0))

def calculate_player_points(answer, player_name):
    submitted = normalise_answer(answer)
    official = normalise_answer(player_name)
    if not submitted:
        return 0
    if submitted == official:
        return 10
    parts = {normalise_answer(part) for part in player_name.split()}
    return 6 if submitted in parts else 0

def calculate_team_points(answers, team):
    fields = {
        "team_name": (team.name, 10),
        "year_formed": (team.founded_year, 8),
        "stadium": (team.stadium, 6),
        "country": (team.country, 4),
    }
    total = 0
    for field, (official, points) in fields.items():
        submitted = answers.get(field, "")
        if submitted and official and normalise_answer(submitted) == normalise_answer(official):
            total += points
    return total

@transaction.atomic
def award_points(user, mode, reference_id, submitted_answer, points):
    profile, _ = Profile.objects.get_or_create(user=user)
    event, created = ScoreEvent.objects.get_or_create(
        profile=profile, mode=mode, reference_id=str(reference_id),
        defaults={
            "submitted_answer": str(submitted_answer),
            "points_awarded": max(0, int(points)),
        }
    )
    if created and points > 0:
        Profile.objects.filter(pk=profile.pk).update(points=F("points") + points)
    profile.refresh_from_db()
    return {
        "event": event,
        "points_awarded": event.points_awarded if created else 0,
        "total_points": profile.points,
        "already_played": not created,
    }
