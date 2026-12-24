
from collections import defaultdict
from django.db.models import Count, Sum
from .models import (
    FootballPlayer, FootballClub, TransferRecord, PlayerAppearance,
    FootballMatch, HistoricalFact, GameQuestion
)

def _save(mode, key, prompt, answer, explanation="", difficulty="medium",
          base_points=10, image_url="", accepted=None, metadata=None):

    question_metadata = metadata or {}

    obj, created = GameQuestion.objects.get_or_create(
        question_key=key,
        defaults={
            "mode": mode,
            "prompt": prompt,
            "answer": answer,
            "accepted_answers": accepted or [],
            "explanation": explanation,
            "difficulty": difficulty,
            "base_points": base_points,
            "image_url": image_url or "",
            "source_id": key,
            "metadata": question_metadata,
            "is_active": True,
        }
    )

    # Update metadata on existing questions without changing
    # their prompts, answers, or other saved information.
    if not created and question_metadata:
        GameQuestion.objects.filter(pk=obj.pk).update(
            metadata=question_metadata
        )

    return created

def generate_club_history(limit=500):
    created = 0
    clubs = FootballClub.objects.all().iterator()
    for club in clubs:
        records = TransferRecord.objects.filter(
            from_club=club
        ).select_related("player").order_by("transfer_date")[:limit]

        names = list(dict.fromkeys(
            r.player.name for r in records if r.player_id
        ))

        if len(names) < 3:
            records = TransferRecord.objects.filter(
                to_club=club
            ).select_related("player").order_by("transfer_date")[:limit]

            names = list(dict.fromkeys(
                r.player.name for r in records if r.player_id
            ))

        if len(names) < 3:
            continue

        sample = names[:3]
        prompt = (
            "Which club appears in the transfer histories of these three players: "
            + ", ".join(sample) + "?"
        )

        key = f"club-history:{club.transfermarkt_id}:three-players"

        if _save(
            "club_history", key, prompt, club.name,
            f"These players' recorded transfer histories include {club.name}.",
            difficulty="hard", base_points=12,
            accepted=[club.name.replace(" FC", "").strip()],
            metadata={
                "subject_type": "club",
                "subject_id": club.pk,
            }
        ):
            created += 1

    return created


def generate_career_stats(limit=1000):
    created = 0

    stats = (
        PlayerAppearance.objects.values("player_id", "player__name")
        .annotate(
            apps=Count("id"),
            goals=Sum("goals"),
            assists=Sum("assists")
        )
        .filter(apps__gte=20)
        .order_by("-apps")[:limit]
    )

    for row in stats:
        goals = row["goals"] or 0
        assists = row["assists"] or 0

        prompt = (
            f"Which player has {row['apps']} recorded appearances, "
            f"{goals} goals and {assists} assists?"
        )

        key = f"career:{row['player_id']}:{row['apps']}:{goals}:{assists}"

        if _save(
            "career_stats", key, prompt, row["player__name"],
            "These figures are calculated from the imported appearance records.",
            difficulty="hard", base_points=12,
            metadata={
                "subject_type": "player",
                "subject_id": row["player_id"],
                "appearances": row["apps"],
                "goals": goals,
                "assists": assists,
            }
        ):
            created += 1

    return created


def generate_decades(limit=2000):
    created = 0

    matches = (
        FootballMatch.objects
        .select_related("competition", "home_club", "away_club")
        .filter(date__isnull=False)
        .order_by("date")[:limit]
    )

    for match in matches:
        decade = (match.date.year // 10) * 10
        answer = f"{decade}s"

        home = match.home_club.name if match.home_club_id else "the home side"
        away = match.away_club.name if match.away_club_id else "the away side"
        comp = (
            match.competition.name
            if match.competition_id
            else "a recorded competition"
        )

        score = ""
        if match.home_goals is not None and match.away_goals is not None:
            score = (
                f" The recorded score was "
                f"{match.home_goals}-{match.away_goals}."
            )

        prompt = (
            f"A recorded match between {home} and {away} in {comp}.{score} "
            "Can you identify the decade in which it took place?"
        )

        key = f"decade:match:{match.source_id}"

        if _save(
            "decade", key, prompt, answer,
            f"The match is dated {match.date.isoformat()}.",
            difficulty="easy", base_points=8,
            accepted=[str(decade), f"{decade}-{decade+9}"],
            metadata={
            "subject_type": "match",
            "subject_id": match.pk,
            }
        ):
            created += 1

    return created


def generate_transfer_history(limit=1000):
    created = 0

    players = (
        FootballPlayer.objects
        .filter(transfers__isnull=False)
        .distinct()[:limit]
    )

    for player in players:
        transfers = list(
            player.transfers
            .select_related("from_club", "to_club")
            .order_by("transfer_date")[:5]
        )

        if len(transfers) < 2:
            continue

        journey = []

        for transfer in transfers:
            if transfer.from_club_id:
                journey.append(transfer.from_club.name)

            if transfer.to_club_id:
                journey.append(transfer.to_club.name)

        journey = list(dict.fromkeys(journey))

        if len(journey) < 3:
            continue

        prompt = (
            "Which player is associated with this recorded club journey: "
            + " → ".join(journey[:5]) + "?"
        )

        key = f"transfer-history:{player.transfermarkt_id}"

        if _save(
            "transfer_history", key, prompt, player.name,
            "The clubs are taken from this player's recorded transfer history.",
            difficulty="hard", base_points=12,
            image_url=player.image_url,
            metadata={
                "subject_type": "player",
                "subject_id": player.pk,
            }
        ):
            created += 1

    return created


def generate_historical(limit=2000):
    created = 0

    facts = (
        HistoricalFact.objects
        .select_related("player", "club", "competition", "national_team")
        .order_by("event_date")[:limit]
    )

    for fact in facts:
        subject = (
            fact.player or fact.club or fact.competition or fact.national_team
        )

        if subject is None or not fact.description or not fact.description.strip():
            continue

        answer = subject.name

        prompt = (
            f"{fact.description.strip()} "
            "Which football figure or organisation does this fact describe?"
        )

        key = f"historical:fact:{fact.pk}"

        subject_type = (
            "player" if fact.player_id
            else "club" if fact.club_id
            else "competition" if fact.competition_id
            else "national_team"
        )

        question_metadata = {
            "subject_type": subject_type,
            "subject_id": subject.pk,
            "source": fact.source_name,
            "source_id": fact.source_id,
        }

        if _save(
            "historical", key, prompt, answer,
            fact.title,
            difficulty="medium",
            base_points=10,
            metadata=question_metadata
        ):
            created += 1

    return created


GENERATORS = {
    "club_history": generate_club_history,
    "career_stats": generate_career_stats,
    "decade": generate_decades,
    "transfer_history": generate_transfer_history,
    "historical": generate_historical,
}


def generate_all_questions():
    return {
        mode: generator()
        for mode, generator in GENERATORS.items()
    }
