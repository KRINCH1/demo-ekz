from django.contrib.auth.hashers import identify_hasher
from django.core.management.base import BaseCommand

from catalog.models import AppUser


class Command(BaseCommand):
    help = "Hashes plaintext passwords loaded from shop.sql."

    def handle(self, *args, **options):
        updated = 0
        skipped = 0

        for user in AppUser.objects.all():
            try:
                identify_hasher(user.password)
            except ValueError:
                user.set_password(user.password)
                user.save(update_fields=["password"])
                updated += 1
            else:
                skipped += 1

        self.stdout.write(self.style.SUCCESS(f"Hashed passwords: {updated}; skipped: {skipped}"))
