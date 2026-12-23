from django.core.management.base import BaseCommand
from core.question_generator import generate_all_questions

class Command(BaseCommand):
    help = "Generate quiz questions from imported football records."

    def handle(self, *args, **options):
        results = generate_all_questions()
        total = sum(results.values())
        for mode, count in results.items():
            self.stdout.write(f"{mode}: {count} new questions")
        self.stdout.write(self.style.SUCCESS(f"Generated {total} new questions."))
