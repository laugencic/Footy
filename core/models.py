
from django.db import models
from django.conf import settings


# =========================================================
# EXISTING MODELS — PRESERVED
# =========================================================

class Team(models.Model):
    name = models.CharField(max_length=100)
    crest = models.URLField(max_length=500, blank=True)
    team_id = models.CharField(max_length=20, unique=True)
    founded_year = models.CharField(max_length=4, blank=True)
    stadium = models.CharField(max_length=200, blank=True)
    country = models.CharField(max_length=100, blank=True)
    nickname = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.name} ({self.team_id})"


class Player(models.Model):
    name = models.CharField(max_length=100)
    photo = models.URLField(blank=True, null=True)
    player_id = models.CharField(max_length=20, unique=True)
    teams_played = models.ManyToManyField(
        Team,
        related_name='former_teams'
    )

    def __str__(self):
        return f"{self.name} details"


# =========================================================
# CONNECTED FOOTBALL DATA
# These models store the imported Transfermarkt data.
# They are separate from the existing API-based models.
# =========================================================

class FootballClub(models.Model):
    transfermarkt_id = models.CharField(
        max_length=30,
        unique=True
    )
    name = models.CharField(max_length=200)
    country = models.CharField(max_length=100, blank=True)
    stadium = models.CharField(max_length=200, blank=True)
    stadium_seats = models.PositiveIntegerField(null=True, blank=True)
    image_url = models.URLField(max_length=500, blank=True)
    wikidata_id = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return self.name


class NationalTeam(models.Model):
    source_id = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=200)
    country = models.CharField(max_length=100, blank=True)
    confederation = models.CharField(max_length=100, blank=True)
    image_url = models.URLField(max_length=500, blank=True)
    fifa_ranking = models.PositiveIntegerField(null=True, blank=True)
    wikidata_id = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return self.name


class Competition(models.Model):
    source_id = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=200)
    competition_type = models.CharField(max_length=100, blank=True)
    sub_type = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    confederation = models.CharField(max_length=100, blank=True)
    wikidata_id = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return self.name


class FootballPlayer(models.Model):
    transfermarkt_id = models.CharField(
        max_length=30,
        unique=True
    )
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    name = models.CharField(max_length=200)
    date_of_birth = models.DateField(null=True, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    position = models.CharField(max_length=100, blank=True)
    sub_position = models.CharField(max_length=100, blank=True)
    height_cm = models.PositiveSmallIntegerField(null=True, blank=True)
    preferred_foot = models.CharField(max_length=20, blank=True)
    image_url = models.URLField(max_length=500, blank=True)

    current_club = models.ForeignKey(
        FootballClub,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_players'
    )

    current_national_team = models.ForeignKey(
        NationalTeam,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_players'
    )

    market_value_eur = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        null=True,
        blank=True
    )

    highest_market_value_eur = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        null=True,
        blank=True
    )

    wikidata_id = models.CharField(max_length=30, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['nationality']),
            models.Index(fields=['position']),
            models.Index(fields=['date_of_birth']),
        ]

    def __str__(self):
        return self.name


class FootballMatch(models.Model):
    source_id = models.CharField(max_length=30, unique=True)

    competition = models.ForeignKey(
        Competition,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='matches'
    )

    season = models.CharField(max_length=20, blank=True)
    round = models.CharField(max_length=100, blank=True)
    date = models.DateField(null=True, blank=True)

    home_club = models.ForeignKey(
        FootballClub,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='home_matches'
    )

    away_club = models.ForeignKey(
        FootballClub,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='away_matches'
    )

    home_national_team = models.ForeignKey(
        NationalTeam,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='home_matches'
    )

    away_national_team = models.ForeignKey(
        NationalTeam,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='away_matches'
    )

    home_goals = models.PositiveSmallIntegerField(null=True, blank=True)
    away_goals = models.PositiveSmallIntegerField(null=True, blank=True)
    stadium = models.CharField(max_length=200, blank=True)
    attendance = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['date']),
            models.Index(fields=['season']),
        ]

    def __str__(self):
        return f"Match {self.source_id}"


# =========================================================
# PLAYER CAREER RECORDS
# =========================================================

class TransferRecord(models.Model):
    source_key = models.CharField(max_length=100, unique=True)

    player = models.ForeignKey(
        FootballPlayer,
        on_delete=models.CASCADE,
        related_name='transfers'
    )

    transfer_date = models.DateField(null=True, blank=True)
    transfer_season = models.CharField(max_length=20, blank=True)

    from_club = models.ForeignKey(
        FootballClub,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='outgoing_transfers'
    )

    to_club = models.ForeignKey(
        FootballClub,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='incoming_transfers'
    )

    transfer_fee = models.CharField(max_length=100, blank=True)

    market_value_eur = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        null=True,
        blank=True
    )

    class Meta:
        indexes = [
            models.Index(fields=['transfer_date']),
            models.Index(fields=['transfer_season']),
        ]

    def __str__(self):
        return f"{self.player.name} transfer"


class PlayerAppearance(models.Model):
    source_id = models.CharField(max_length=100, unique=True)

    player = models.ForeignKey(
        FootballPlayer,
        on_delete=models.CASCADE,
        related_name='appearances'
    )

    match = models.ForeignKey(
        FootballMatch,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='player_appearances'
    )

    club = models.ForeignKey(
        FootballClub,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='appearances'
    )

    date = models.DateField(null=True, blank=True)
    goals = models.PositiveSmallIntegerField(default=0)
    assists = models.PositiveSmallIntegerField(default=0)
    yellow_cards = models.PositiveSmallIntegerField(default=0)
    red_cards = models.PositiveSmallIntegerField(default=0)
    minutes_played = models.PositiveSmallIntegerField(default=0)

    class Meta:
        indexes = [
            models.Index(fields=['player', 'date']),
            models.Index(fields=['club', 'date']),
        ]

    def __str__(self):
        return f"{self.player.name} appearance"


class PlayerValuation(models.Model):
    source_key = models.CharField(max_length=100, unique=True)

    player = models.ForeignKey(
        FootballPlayer,
        on_delete=models.CASCADE,
        related_name='valuations'
    )

    date = models.DateField(null=True, blank=True)

    market_value_eur = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        null=True,
        blank=True
    )

    club = models.ForeignKey(
        FootballClub,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='player_valuations'
    )

    class Meta:
        indexes = [
            models.Index(fields=['player', 'date']),
        ]

    def __str__(self):
        return f"{self.player.name} valuation"


# =========================================================
# HISTORICAL FACTS
# Wikidata and other verified sources can enrich these.
# =========================================================

class HistoricalFact(models.Model):
    player = models.ForeignKey(
        FootballPlayer,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='historical_facts'
    )

    club = models.ForeignKey(
        FootballClub,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='historical_facts'
    )

    competition = models.ForeignKey(
        Competition,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='historical_facts'
    )

    national_team = models.ForeignKey(
        NationalTeam,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='historical_facts'
    )

    title = models.CharField(max_length=250)
    description = models.TextField()
    event_date = models.DateField(null=True, blank=True)

    source_name = models.CharField(max_length=100, blank=True)
    source_id = models.CharField(max_length=100, blank=True)
    source_url = models.URLField(max_length=500, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['event_date']),
            models.Index(fields=['source_name']),
        ]

    def __str__(self):
        return self.title


# =========================================================
# QUESTION SYSTEM
# =========================================================

class GameQuestion(models.Model):

    GAME_MODES = [
        ('club_history', 'Club Through History'),
        ('career_stats', 'Career Statistics'),
        ('decade', 'Guess the Decade'),
        ('transfer_history', 'Transfer History'),
        ('historical', 'Historical Football'),
    ]

    DIFFICULTIES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
        ('expert', 'Expert'),
    ]

    mode = models.CharField(max_length=30, choices=GAME_MODES)
    prompt = models.TextField()
    answer = models.CharField(max_length=200)
    accepted_answers = models.JSONField(default=list, blank=True)
    explanation = models.TextField(blank=True)
    image_url = models.URLField(max_length=500, blank=True)
    source_id = models.CharField(max_length=100, blank=True)

    question_key = models.CharField(
        max_length=150,
        unique=True,
        null=True,
        blank=True
    )

    metadata = models.JSONField(default=dict, blank=True)

    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTIES,
        default='medium'
    )

    base_points = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['mode', 'is_active']),
            models.Index(fields=['difficulty']),
        ]

    def __str__(self):
        return f"{self.get_mode_display()} - {self.prompt[:50]}"


class GameAttempt(models.Model):
    profile = models.ForeignKey(
        'metrics.Profile',
        on_delete=models.CASCADE,
        related_name='game_attempts'
    )

    question = models.ForeignKey(
        GameQuestion,
        on_delete=models.CASCADE,
        related_name='attempts'
    )

    submitted_answer = models.TextField(blank=True)
    is_correct = models.BooleanField(default=False)
    points_awarded = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['profile', 'created_at']),
            models.Index(fields=['question', 'is_correct']),
        ]

    def __str__(self):
        return f"{self.profile} - {self.question_id} - {self.is_correct}"


class ScoreEvent(models.Model):

    GAME_MODES = [
        ('players', 'Guess the Player'),
        ('teams', 'Guess the Team'),
        ('club_history', 'Club Through History'),
        ('career_stats', 'Career Statistics'),
        ('decade', 'Guess the Decade'),
        ('transfer_history', 'Transfer History'),
        ('historical', 'Historical Football'),
    ]

    profile = models.ForeignKey(
        'metrics.Profile',
        on_delete=models.CASCADE,
        related_name='score_events'
    )

    mode = models.CharField(max_length=30, choices=GAME_MODES)
    reference_id = models.CharField(max_length=150)
    submitted_answer = models.TextField(blank=True)
    points_awarded = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['profile', 'mode', 'reference_id'],
                name='unique_profile_game_reference'
            )
        ]

        indexes = [
            models.Index(fields=['profile', 'mode']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.profile} - {self.mode} - {self.points_awarded} points"
