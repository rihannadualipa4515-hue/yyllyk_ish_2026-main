import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connections
from django.utils import timezone as django_timezone


class Command(BaseCommand):
    help = "Create and verify a consistent SQLite database backup"

    def add_arguments(self, parser):
        parser.add_argument("--directory", type=Path)
        parser.add_argument("--retention-days", type=int)

    def handle(self, *args, **options):
        connection = connections["default"]
        if connection.vendor != "sqlite":
            raise CommandError("This backup command requires SQLite.")
        if connection.settings_dict["NAME"] == ":memory:":
            raise CommandError("An in-memory SQLite database cannot be backed up.")

        backup_directory = options["directory"] or Path(
            os.environ.get(
                "DJANGO_BACKUP_DIR",
                str(settings.BASE_DIR / "backups"),
            )
        )
        retention_days = options["retention_days"]
        if retention_days is None:
            retention_days = int(os.environ.get("DJANGO_BACKUP_RETENTION_DAYS", "30"))
        if retention_days < 1:
            raise CommandError("Backup retention must be at least one day.")

        backup_directory.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        destination = backup_directory / f"db-backup-{timestamp}.sqlite3"
        source = None
        target = None
        verified = False
        try:
            connection.ensure_connection()
            source = connection.connection
            target = sqlite3.connect(destination)
            source.backup(target)
            integrity = target.execute("PRAGMA integrity_check").fetchone()
            if not integrity or integrity[0] != "ok":
                raise CommandError("SQLite backup failed its integrity check.")
            verified = True
        except sqlite3.Error as error:
            raise CommandError(f"Could not create SQLite backup: {error}") from error
        finally:
            if target is not None:
                target.close()
            if not verified:
                try:
                    destination.unlink()
                except FileNotFoundError:
                    pass

        if os.name != "nt":
            destination.chmod(0o600)

        cutoff = django_timezone.now() - timedelta(days=retention_days)
        for old_backup in backup_directory.glob("db-backup-*.sqlite3"):
            if old_backup == destination:
                continue
            if datetime.fromtimestamp(
                old_backup.stat().st_mtime,
                tz=django_timezone.get_current_timezone(),
            ) < cutoff:
                old_backup.unlink()

        self.stdout.write(self.style.SUCCESS(f"Verified backup created: {destination}"))
