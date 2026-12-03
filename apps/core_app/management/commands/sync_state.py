# apps/core_app/management/commands/sync_state.py
import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.core_app.models import State


class Command(BaseCommand):
    help = "Sync Iranian provinces (states) from JSON file into the State table."

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default="state.json",
            help="Path to the provinces JSON file (default: state.json)",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Parse and validate without writing to the database.",
        )

    def handle(self, *args, **options):
        file_path = Path(options["file"])
        if not file_path.exists():
            self.stderr.write(self.style.ERROR(f"File not found: {file_path}"))
            return

        with file_path.open(encoding="utf-8") as f:
            data = json.load(f)

        self.stdout.write(f"Loaded {len(data)} provinces from {file_path}")

        dry_run = options["dry_run"]
        now = timezone.now()

        to_create = []
        to_update = []

        # همه id های موجود را یک‌جا بگیر
        existing = {
            s.id: s for s in State.objects.filter(id__in=[p["id"] for p in data])
        }

        for item in data:
            sid = item["id"]
            name = item["name"].strip()

            if sid in existing:
                obj = existing[sid]
                changed = False
                if obj.name != name:
                    obj.name = name
                    changed = True
                if not obj.is_active:
                    obj.is_active = True
                    changed = True
                if changed:
                    obj.updated_at = now
                    to_update.append(obj)
            else:
                to_create.append(
                    State(
                        id=sid,
                        name=name,
                        is_active=True,
                        is_deleted=False,
                        created_at=now,
                        updated_at=now,
                    )
                )

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    f"[dry-run] would create={len(to_create)}, update={len(to_update)}"
                )
            )
            return

        with transaction.atomic():
            if to_create:
                State.objects.bulk_create(to_create, batch_size=500)
            if to_update:
                State.objects.bulk_update(
                    to_update, ["name", "is_active", "updated_at"], batch_size=500
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. created={len(to_create)}, updated={len(to_update)}"
            )
        )
