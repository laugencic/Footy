
from django.contrib import admin
from .models import (
    Player, Team,
    FootballClub, FootballPlayer,
    NationalTeam, Competition,
    FootballMatch, TransferRecord,
    PlayerAppearance, PlayerValuation,
    HistoricalFact, GameQuestion,
    GameAttempt, ScoreEvent,
)


# --------------------------------------------------
# LEGACY DATA
# --------------------------------------------------

@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("name", "player_id")
    search_fields = ("name", "player_id")
    list_per_page = 50


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "founded_year", "stadium")
    search_fields = ("name", "country")
    list_filter = ("country",)
    list_per_page = 50


# --------------------------------------------------
# MAIN FOOTBALL DATABASE
# --------------------------------------------------

@admin.register(FootballPlayer)
class FootballPlayerAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "nationality",
        "position",
        "current_club",
        "date_of_birth",
        "wikidata_id",
    )

    search_fields = (
        "name",
        "first_name",
        "last_name",
        "nationality",
        "transfermarkt_id",
        "wikidata_id",
    )

    list_filter = (
        "position",
        "nationality",
        "preferred_foot",
    )

    autocomplete_fields = (
        "current_club",
        "current_national_team",
    )

    list_per_page = 50
    ordering = ("name",)


@admin.register(FootballClub)
class FootballClubAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "country",
        "stadium",
        "stadium_seats",
        "wikidata_id",
    )

    search_fields = (
        "name",
        "country",
        "transfermarkt_id",
        "wikidata_id",
    )

    list_filter = ("country",)
    list_per_page = 50
    ordering = ("name",)


@admin.register(NationalTeam)
class NationalTeamAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "country",
        "confederation",
        "fifa_ranking",
        "wikidata_id",
    )

    search_fields = ("name", "country", "wikidata_id")
    list_filter = ("confederation",)
    list_per_page = 50


@admin.register(Competition)
class CompetitionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "competition_type",
        "country",
        "confederation",
        "wikidata_id",
    )

    search_fields = ("name", "country", "wikidata_id")
    list_filter = ("competition_type", "country")
    list_per_page = 50


# --------------------------------------------------
# FOOTBALL STATISTICS
# --------------------------------------------------

@admin.register(FootballMatch)
class FootballMatchAdmin(admin.ModelAdmin):
    list_display = (
        "date",
        "competition",
        "home_club",
        "away_club",
        "home_goals",
        "away_goals",
        "season",
    )

    search_fields = (
        "home_club__name",
        "away_club__name",
        "competition__name",
        "source_id",
    )

    list_filter = ("season", "date", "competition")
    date_hierarchy = "date"
    list_per_page = 50


@admin.register(TransferRecord)
class TransferRecordAdmin(admin.ModelAdmin):
    list_display = (
        "player",
        "transfer_date",
        "from_club",
        "to_club",
        "transfer_fee",
    )

    search_fields = (
        "player__name",
        "from_club__name",
        "to_club__name",
    )

    list_filter = ("transfer_season", "transfer_date")
    date_hierarchy = "transfer_date"
    list_per_page = 50


@admin.register(PlayerAppearance)
class PlayerAppearanceAdmin(admin.ModelAdmin):
    list_display = (
        "player",
        "date",
        "club",
        "goals",
        "assists",
        "minutes_played",
    )

    search_fields = (
        "player__name",
        "club__name",
    )

    list_filter = ("date", "club")
    date_hierarchy = "date"
    list_per_page = 50


@admin.register(PlayerValuation)
class PlayerValuationAdmin(admin.ModelAdmin):
    list_display = (
        "player",
        "date",
        "market_value_eur",
        "club",
    )

    search_fields = ("player__name", "club__name")
    list_filter = ("date",)
    date_hierarchy = "date"
    list_per_page = 50


# --------------------------------------------------
# HISTORICAL FOOTBALL
# --------------------------------------------------

@admin.register(HistoricalFact)
class HistoricalFactAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "player",
        "club",
        "competition",
        "national_team",
        "event_date",
        "source_name",
    )

    search_fields = (
        "title",
        "description",
        "player__name",
        "club__name",
        "competition__name",
    )

    list_filter = ("source_name", "event_date")
    date_hierarchy = "event_date"
    list_per_page = 50


# --------------------------------------------------
# GAME SYSTEM
# --------------------------------------------------

@admin.register(GameQuestion)
class GameQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "prompt",
        "mode",
        "difficulty",
        "base_points",
        "is_active",
    )

    search_fields = ("prompt", "answer", "question_key")
    list_filter = ("mode", "difficulty", "is_active")
    list_per_page = 50


@admin.register(GameAttempt)
class GameAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "profile",
        "question",
        "is_correct",
        "points_awarded",
        "created_at",
    )

    list_filter = ("is_correct", "created_at")
    search_fields = ("profile__user__username",)
    date_hierarchy = "created_at"
    list_per_page = 50


@admin.register(ScoreEvent)
class ScoreEventAdmin(admin.ModelAdmin):
    list_display = (
        "profile",
        "mode",
        "reference_id",
        "points_awarded",
        "created_at",
    )

    search_fields = ("profile__user__username", "reference_id")
    list_filter = ("mode", "created_at")
    date_hierarchy = "created_at"
    list_per_page = 50
