from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.db.models import Count
from metrics.models import Profile
from .models import GameQuestion, GameAttempt, ScoreEvent
from .scoring import calculate_points, award_points
from .question_generator import GENERATORS

def home(request):
    return render(request, "home.html")

def about(request):
    return render(request, "about.html")

def faq(request):
    return render(request, "faq.html")

def rankings(request):
    profiles = (Profile.objects.filter(user__isnull=False)
                .select_related("user").order_by("-points", "user__username"))
    leaderboard = [
        {"position": position, "profile": profile}
        for position, profile in enumerate(profiles, start=1)
    ]
    return render(request, "rankings.html", {
        "top_players": leaderboard[:3],
        "other_players": leaderboard[3:],
        "leaderboard": leaderboard,
    })

GAME_MODES = {
    "club-history": {
        "mode": "club_history", "title": "Club Through History",
        "description": "Identify the club from players in its recorded transfer history.",
        "icon": "fa-landmark",
    },
    "career-stats": {
        "mode": "career_stats", "title": "Career Statistics",
        "description": "Identify the player from their recorded career numbers.",
        "icon": "fa-chart-simple",
    },
    "decade": {
        "mode": "decade", "title": "Guess the Decade",
        "description": "Use match details to identify the decade.",
        "icon": "fa-clock-rotate-left",
    },
    "transfer-history": {
        "mode": "transfer_history", "title": "Transfer History",
        "description": "Follow a player's club journey and identify the player.",
        "icon": "fa-right-left",
    },
    "historical": {
        "mode": "historical", "title": "Historical Football",
        "description": "Test your knowledge of verified football history.",
        "icon": "fa-trophy",
    },
}

def games(request):
    return render(request, "games.html", {"game_modes": GAME_MODES})

@login_required
def game_mode(request, mode):
    config = GAME_MODES.get(mode)
    if not config:
        return render(request, "games.html", status=404)

    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        question = get_object_or_404(
            GameQuestion, pk=request.POST.get("question_id"),
            mode=config["mode"], is_active=True
        )
        answer = request.POST.get("answer", "").strip()
        accepted = [question.answer, *(question.accepted_answers or [])]
        accepted_normalised = {
            str(item).strip().casefold() for item in accepted if item
        }
        correct = bool(answer) and answer.casefold() in accepted_normalised

        points = calculate_points(question.base_points, question.difficulty) if correct else 0

        attempt = GameAttempt.objects.create(
            profile=profile,
            question=question,
            submitted_answer=answer,
            is_correct=correct,
            points_awarded=points,
        )

        result = None
        if correct:
            result = award_points(
                user=request.user,
                mode=config["mode"],
                reference_id=question.pk,
                submitted_answer=answer,
                points=points,
            )
            profile.refresh_from_db()

        return render(request, "game_mode.html", {
            "config": config,
            "mode": mode,
            "question": question,
            "attempt": attempt,
            "result": result,
            "is_correct": correct,
            "correct_answer": question.answer,
            "profile": profile,
            "answered": True,
        })

    rewarded_ids = [
        int(reference_id)
        for reference_id in ScoreEvent.objects.filter(
            profile=profile,
            mode=config["mode"]
        ).values_list("reference_id", flat=True)
        if str(reference_id).isdigit()
    ]

    question = (GameQuestion.objects.filter(
        mode=config["mode"], is_active=True
    ).exclude(pk__in=rewarded_ids).order_by("?").first())

    if question is None:
        generator = GENERATORS.get(config["mode"])
        if generator:
            generator()
            question = (GameQuestion.objects.filter(
                mode=config["mode"], is_active=True
            ).exclude(pk__in=rewarded_ids).order_by("?").first())

    return render(request, "game_mode.html", {
        "config": config, "mode": mode,
        "question": question, "profile": profile,
    })
