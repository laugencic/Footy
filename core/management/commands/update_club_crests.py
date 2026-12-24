
import requests
from django.core.management.base import BaseCommand
from core.models import FootballClub
from concurrent.futures import ThreadPoolExecutor, as_completed


class Command(BaseCommand):
    help = "Update FootballClub crest image URLs using Transfermarkt IDs."

    BASE_URL = "https://tmssl.akamaized.net/images/wappen/head/{}.png"

    def add_arguments(self, parser):
        parser.add_argument(
            "--workers",
            type=int,
            default=5,
            help="Number of simultaneous image checks."
        )

    def check_crest(self, club):
        image_url = self.BASE_URL.format(club.transfermarkt_id)

        try:
            response = requests.get(
                image_url,
                timeout=15,
                headers={
                    "User-Agent": "Mozilla/5.0"
                },
                stream=True
            )

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if response.status_code == 200 and content_type.startswith("image/"):
                return club.pk, image_url, None

            return club.pk, None, (
                f"HTTP {response.status_code}, "
                f"Content-Type: {content_type}"
            )

        except requests.RequestException as error:
            return club.pk, None, str(error)

        finally:
            if "response" in locals():
                response.close()

    def handle(self, *args, **options):
        clubs = list(FootballClub.objects.all())
        workers = max(1, options["workers"])

        self.stdout.write(
            f"Checking crests for {len(clubs)} clubs..."
        )

        updated = 0
        failed = []

        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = [
                executor.submit(self.check_crest, club)
                for club in clubs
            ]

            for future in as_completed(futures):
                club_id, image_url, error = future.result()

                if image_url:
                    FootballClub.objects.filter(
                        pk=club_id
                    ).update(image_url=image_url)

                    updated += 1

                else:
                    club = next(c for c in clubs if c.pk == club_id)

                    failed.append({
                        "name": club.name,
                        "id": club.transfermarkt_id,
                        "error": error
                    })

                processed = updated + len(failed)

                if processed % 50 == 0:
                    self.stdout.write(
                        f"Checked {processed}/{len(clubs)} clubs..."
                    )

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully updated: {updated}"
            )
        )

        self.stdout.write(
            self.style.WARNING(
                f"Could not retrieve: {len(failed)}"
            )
        )

        if failed:
            self.stdout.write("\nClubs without accessible crests:")

            for club in failed:
                self.stdout.write(
                    f"- {club['name']} "
                    f"(ID: {club['id']}): {club['error']}"
                )

        self.stdout.write("\nCrest update finished.")
