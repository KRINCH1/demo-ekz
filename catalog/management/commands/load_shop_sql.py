from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection


class Command(BaseCommand):
    help = "Loads database/shop.sql into the configured PostgreSQL database."

    def add_arguments(self, parser):
        parser.add_argument(
            "--path",
            default=str(settings.BASE_DIR / "database" / "shop.sql"),
            help="Path to the SQL dump.",
        )

    def handle(self, *args, **options):
        if connection.vendor != "postgresql":
            raise CommandError("shop.sql uses PostgreSQL syntax. Use the PostgreSQL database settings.")

        sql_path = Path(options["path"])
        if not sql_path.exists():
            raise CommandError(f"SQL file not found: {sql_path}")

        sql = sql_path.read_text(encoding="utf-8")
        with connection.cursor() as cursor:
            cursor.execute(sql)

        self.stdout.write(self.style.SUCCESS(f"Loaded SQL dump: {sql_path}"))
