import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from core.models import (
    FootballClub, FootballPlayer, NationalTeam, Competition, FootballMatch,
    TransferRecord, PlayerAppearance, PlayerValuation,
)

BATCH = 2000

def rows(path):
    if not path.exists():
        return
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)

def clean(value):
    value = (value or "").strip()
    return "" if value.lower() in {"nan", "none", "null"} else value

def integer(value):
    try:
        return int(float(clean(value)))
    except (ValueError, TypeError):
        return None

def decimal(value):
    try:
        raw = clean(value).replace(",", "")
        return Decimal(raw) if raw else None
    except (InvalidOperation, ValueError):
        return None

def parsed_date(value):
    value = clean(value)
    if not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None

def batches(iterable, size=BATCH):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) >= size:
            yield batch
            batch = []
    if batch:
        yield batch

class Command(BaseCommand):
    help = "Import the supported Transfermarkt CSV files into Footy's football database."

    def add_arguments(self, parser):
        parser.add_argument("directory", help="Folder containing the Transfermarkt CSV files")

    def handle(self, *args, **options):
        folder = Path(options["directory"])
        if not folder.is_dir():
            raise CommandError(f"Not a directory: {folder}")

        self.import_clubs(folder)
        self.import_competitions(folder)
        self.import_national_teams(folder)
        self.import_players(folder)
        self.import_matches(folder)
        self.import_transfers(folder)
        self.import_appearances(folder)
        self.import_valuations(folder)
        self.stdout.write(self.style.SUCCESS("Football CSV import finished."))

    def import_clubs(self, folder):
        path = folder / "clubs.csv"
        if not path.exists():
            self.stdout.write("Skipping clubs.csv (not found)")
            return
        objects = []
        for row in rows(path):
            source_id = clean(row.get("club_id"))
            name = clean(row.get("name"))
            if not source_id or not name:
                continue
            objects.append(FootballClub(
                transfermarkt_id=source_id,
                name=name,
                stadium=clean(row.get("stadium_name")),
                stadium_seats=integer(row.get("stadium_seats")),
                image_url=clean(row.get("url")),
            ))
        with transaction.atomic():
            for batch in batches(objects):
                FootballClub.objects.bulk_create(
                    batch, batch_size=BATCH, ignore_conflicts=True
                )
        self.stdout.write(f"Clubs processed: {len(objects)}")

    def import_competitions(self, folder):
        path = folder / "competitions.csv"
        if not path.exists():
            self.stdout.write("Skipping competitions.csv (not found)")
            return
        objects = []
        for row in rows(path):
            source_id = clean(row.get("competition_id"))
            name = clean(row.get("name"))
            if source_id and name:
                objects.append(Competition(
                    source_id=source_id,
                    name=name,
                    competition_type=clean(row.get("type")),
                    sub_type=clean(row.get("sub_type")),
                    country=clean(row.get("country_name")),
                    confederation=clean(row.get("confederation")),
                ))
        with transaction.atomic():
            for batch in batches(objects):
                Competition.objects.bulk_create(batch, batch_size=BATCH, ignore_conflicts=True)
        self.stdout.write(f"Competitions processed: {len(objects)}")

    def import_national_teams(self, folder):
        path = folder / "national_teams.csv"
        if not path.exists():
            self.stdout.write("Skipping national_teams.csv (not found)")
            return
        objects = []
        for row in rows(path):
            source_id = clean(row.get("national_team_id"))
            name = clean(row.get("name"))
            if source_id and name:
                objects.append(NationalTeam(
                    source_id=source_id,
                    name=name,
                    country=clean(row.get("country_name")),
                    confederation=clean(row.get("confederation")),
                    image_url=clean(row.get("team_image_url")),
                    fifa_ranking=integer(row.get("fifa_ranking")),
                ))
        with transaction.atomic():
            for batch in batches(objects):
                NationalTeam.objects.bulk_create(batch, batch_size=BATCH, ignore_conflicts=True)
        self.stdout.write(f"National teams processed: {len(objects)}")

    def import_players(self, folder):
        path = folder / "players.csv"
        if not path.exists():
            self.stdout.write("Skipping players.csv (not found)")
            return
        clubs = dict(FootballClub.objects.values_list("transfermarkt_id", "id"))
        national = dict(NationalTeam.objects.values_list("source_id", "id"))
        objects = []
        for row in rows(path):
            source_id = clean(row.get("player_id"))
            name = clean(row.get("name"))
            if not source_id or not name:
                continue
            objects.append(FootballPlayer(
                transfermarkt_id=source_id,
                first_name=clean(row.get("first_name")),
                last_name=clean(row.get("last_name")),
                name=name,
                date_of_birth=parsed_date(row.get("date_of_birth")),
                nationality=clean(row.get("country_of_citizenship")),
                position=clean(row.get("position")),
                sub_position=clean(row.get("sub_position")),
                height_cm=integer(row.get("height_in_cm")),
                preferred_foot=clean(row.get("foot")),
                image_url=clean(row.get("image_url")),
                current_club_id=clubs.get(clean(row.get("current_club_id"))),
                current_national_team_id=national.get(clean(row.get("current_national_team_id"))),
                market_value_eur=decimal(row.get("market_value_in_eur")),
                highest_market_value_eur=decimal(row.get("highest_market_value_in_eur")),
            ))
        with transaction.atomic():
            for batch in batches(objects):
                FootballPlayer.objects.bulk_create(batch, batch_size=BATCH, ignore_conflicts=True)
        self.stdout.write(f"Players processed: {len(objects)}")

    def import_matches(self, folder):
        path = folder / "games.csv"
        if not path.exists():
            self.stdout.write("Skipping games.csv (not found)")
            return
        clubs = dict(FootballClub.objects.values_list("transfermarkt_id", "id"))
        competitions = dict(Competition.objects.values_list("source_id", "id"))
        objects = []
        for row in rows(path):
            source_id = clean(row.get("game_id"))
            if not source_id:
                continue
            objects.append(FootballMatch(
                source_id=source_id,
                competition_id=competitions.get(clean(row.get("competition_id"))),
                season=clean(row.get("season")),
                round=clean(row.get("round")),
                date=parsed_date(row.get("date")),
                home_club_id=clubs.get(clean(row.get("home_club_id"))),
                away_club_id=clubs.get(clean(row.get("away_club_id"))),
                home_goals=integer(row.get("home_club_goals")),
                away_goals=integer(row.get("away_club_goals")),
                stadium=clean(row.get("stadium")),
                attendance=integer(row.get("attendance")),
            ))
        with transaction.atomic():
            for batch in batches(objects):
                FootballMatch.objects.bulk_create(batch, batch_size=BATCH, ignore_conflicts=True)
        self.stdout.write(f"Matches processed: {len(objects)}")

    def import_transfers(self, folder):
        path = folder / "transfers.csv"
        if not path.exists():
            self.stdout.write("Skipping transfers.csv (not found)")
            return
        players = dict(FootballPlayer.objects.values_list("transfermarkt_id", "id"))
        clubs = dict(FootballClub.objects.values_list("transfermarkt_id", "id"))
        objects = []
        for index, row in enumerate(rows(path)):
            player_id = players.get(clean(row.get("player_id")))
            if not player_id:
                continue
            transfer_date = parsed_date(row.get("transfer_date"))
            # Ignore future-dated records; the source includes some dates beyond the current dataset period.
            if transfer_date and transfer_date > date.today():
                continue
            from_id = clubs.get(clean(row.get("from_club_id")))
            to_id = clubs.get(clean(row.get("to_club_id")))
            key = f"{clean(row.get('player_id'))}:{clean(row.get('transfer_date'))}:{clean(row.get('from_club_id'))}:{clean(row.get('to_club_id'))}:{index}"
            objects.append(TransferRecord(
                source_key=key,
                player_id=player_id,
                transfer_date=transfer_date,
                transfer_season=clean(row.get("transfer_season")),
                from_club_id=from_id,
                to_club_id=to_id,
                transfer_fee=clean(row.get("transfer_fee")),
                market_value_eur=decimal(row.get("market_value_in_eur")),
            ))
        with transaction.atomic():
            for batch in batches(objects):
                TransferRecord.objects.bulk_create(batch, batch_size=BATCH, ignore_conflicts=True)
        self.stdout.write(f"Transfers processed: {len(objects)}")

    def import_appearances(self, folder):
        path = folder / "appearances.csv"
        if not path.exists():
            self.stdout.write("Skipping appearances.csv (not found)")
            return
        players = dict(FootballPlayer.objects.values_list("transfermarkt_id", "id"))
        clubs = dict(FootballClub.objects.values_list("transfermarkt_id", "id"))
        match_ids = dict(FootballMatch.objects.values_list("source_id", "id"))
        total = 0
        batch = []
        for row in rows(path):
            source_id = clean(row.get("appearance_id"))
            player_id = players.get(clean(row.get("player_id")))
            if not source_id or not player_id:
                continue
            batch.append(PlayerAppearance(
                source_id=source_id,
                player_id=player_id,
                match_id=match_ids.get(clean(row.get("game_id"))),
                club_id=clubs.get(clean(row.get("player_club_id"))),
                date=parsed_date(row.get("date")),
                goals=integer(row.get("goals")) or 0,
                assists=integer(row.get("assists")) or 0,
                yellow_cards=integer(row.get("yellow_cards")) or 0,
                red_cards=integer(row.get("red_cards")) or 0,
                minutes_played=integer(row.get("minutes_played")) or 0,
            ))
            if len(batch) >= BATCH:
                PlayerAppearance.objects.bulk_create(batch, batch_size=BATCH, ignore_conflicts=True)
                total += len(batch)
                batch = []
                if total % 100000 < BATCH:
                    self.stdout.write(f"Appearances processed: {total}")
        if batch:
            PlayerAppearance.objects.bulk_create(batch, batch_size=BATCH, ignore_conflicts=True)
            total += len(batch)
        self.stdout.write(f"Appearances processed: {total}")

    def import_valuations(self, folder):
        path = folder / "player_valuations.csv"
        if not path.exists():
            self.stdout.write("Skipping player_valuations.csv (not found)")
            return
        players = dict(FootballPlayer.objects.values_list("transfermarkt_id", "id"))
        clubs = dict(FootballClub.objects.values_list("transfermarkt_id", "id"))
        objects = []
        for index, row in enumerate(rows(path)):
            player_id = players.get(clean(row.get("player_id")))
            if not player_id:
                continue
            key = f"{clean(row.get('player_id'))}:{clean(row.get('date'))}:{index}"
            objects.append(PlayerValuation(
                source_key=key,
                player_id=player_id,
                date=parsed_date(row.get("date")),
                market_value_eur=decimal(row.get("market_value_in_eur")),
                club_id=clubs.get(clean(row.get("current_club_id"))),
            ))
            if len(objects) >= BATCH:
                PlayerValuation.objects.bulk_create(objects, batch_size=BATCH, ignore_conflicts=True)
                objects = []
        if objects:
            PlayerValuation.objects.bulk_create(objects, batch_size=BATCH, ignore_conflicts=True)
        self.stdout.write("Player valuations processed.")
