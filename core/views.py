from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.db.models import Count
from metrics.models import Profile
from .models import GameQuestion, GameAttempt, ScoreEvent
from .question_generator import GENERATORS
from .scoring import calculate_points, award_points, normalise_answer
from django.shortcuts import redirect
import random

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

def get_answered_subjects(profile, mode):
    rewarded_ids = list(
        ScoreEvent.objects.filter(
            profile=profile,
            mode=mode
        ).values_list("reference_id", flat=True)
    )

    answered_questions = GameQuestion.objects.filter(
        pk__in=[
            int(question_id)
            for question_id in rewarded_ids
            if str(question_id).isdigit()
        ]
    )

    subjects = set()

    for question in answered_questions:
        metadata = question.metadata or {}

        subject_type = metadata.get("subject_type")
        subject_id = metadata.get("subject_id")

        if subject_type and subject_id is not None:
            subjects.add((subject_type, str(subject_id)))

    return subjects

@login_required
def game_mode(request, mode):
    config = GAME_MODES.get(mode)

    if not config:
        return render(request, "games.html", status=404)

    profile, _ = Profile.objects.get_or_create(user=request.user)

    # Questions skipped by this player during this session
    skipped_key = f"skipped_questions_{config['mode']}"
    skipped_ids = request.session.get(skipped_key, [])

    if request.method == "POST":
        question = get_object_or_404(
            GameQuestion,
            pk=request.POST.get("question_id"),
            mode=config["mode"],
            is_active=True
        )

        action = request.POST.get("action", "submit")

        # NEXT BUTTON: skip without recording an incorrect answer
        if action == "next":
            if question.pk not in skipped_ids:
                skipped_ids.append(question.pk)

            request.session[skipped_key] = skipped_ids
            return redirect("game_mode", mode=mode)

        # SUBMIT BUTTON
        answer = request.POST.get("answer", "").strip()

        accepted = [
            question.answer,
            *(question.accepted_answers or [])
        ]

        accepted_normalised = {
            normalise_answer(item)
            for item in accepted if item
        }

        correct = (
            bool(answer)
            and normalise_answer(answer) in accepted_normalised
        )

        points = (
            calculate_points(
                question.base_points,
                question.difficulty
            )
            if correct else 0
        )

        attempt = GameAttempt.objects.create(
            profile=profile,
            question=question,
            submitted_answer=answer,
            is_correct=correct,
            points_awarded=points,
        )
        if question.pk not in skipped_ids:
            skipped_ids.append(question.pk)

        request.session[skipped_key] = skipped_ids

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

    # GET: select an unanswered and unskipped question

    answered_subjects = get_answered_subjects(
        profile,
        config["mode"]
    )

    excluded_ids = set(skipped_ids)

    questions = GameQuestion.objects.filter(
        mode=config["mode"],
        is_active=True
    ).exclude(
        pk__in=excluded_ids
    )

    available_questions = []

    for question in questions:
        metadata = question.metadata or {}

        subject_type = metadata.get("subject_type")
        subject_id = metadata.get("subject_id")

        subject = (
            (subject_type, str(subject_id))
            if subject_type and subject_id is not None
            else None
        )

        # Exclude subjects the player has already identified correctly.
        if subject and subject in answered_subjects:
            continue

        available_questions.append(question)

    question = (
        random.choice(available_questions)
        if available_questions
        else None
    )

    return render(request, "game_mode.html", {
        "config": config,
        "mode": mode,
        "question": question,
        "profile": profile,
    })