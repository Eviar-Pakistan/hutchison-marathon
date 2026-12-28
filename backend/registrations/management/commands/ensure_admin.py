import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


def upsert_staff_user(username, password, *, superuser=True):
    User = get_user_model()
    user, created = User.objects.get_or_create(
        username=username,
        defaults={"is_staff": True, "is_superuser": superuser, "is_active": True},
    )
    user.is_staff = True
    user.is_superuser = superuser
    user.is_active = True
    user.set_password(password)
    user.save()
    return user, created


class Command(BaseCommand):
    help = "Create or update the staff admin and ops users from environment variables."

    def handle(self, *args, **options):
        username = os.getenv("ADMIN_USERNAME", "admin").strip()
        password = os.getenv("ADMIN_PASSWORD", "").strip()
        if not username or not password:
            self.stderr.write("ADMIN_USERNAME and ADMIN_PASSWORD must be set in backend/.env")
            return

        _, created = upsert_staff_user(username, password, superuser=True)
        action = "Created" if created else "Updated"
        self.stdout.write(self.style.SUCCESS(f"{action} admin user '{username}'."))

        ops_username = os.getenv("OPS_USERNAME", "ops").strip()
        ops_password = os.getenv("OPS_PASSWORD", "admin@123").strip()
        if not ops_username or not ops_password:
            self.stderr.write("OPS_USERNAME and OPS_PASSWORD must be set for the ops login.")
            return

        _, ops_created = upsert_staff_user(ops_username, ops_password, superuser=True)
        ops_action = "Created" if ops_created else "Updated"
        self.stdout.write(self.style.SUCCESS(f"{ops_action} ops user '{ops_username}'."))
