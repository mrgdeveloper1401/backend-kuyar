# apps/core_app/management/commands/sync_state_cities.py
import orjson
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.core_app.models import State, City


class Command(BaseCommand):
    help = "Sync Iranian cities from JSON file into the City table."

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default="state-cities.json",
            help="Path to the cities JSON file (default: state-cities.json)",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Parse and validate without writing to the database.",
        )
        parser.add_argument(
            "--skip-missing-states",
            action="store_true",
            help="Skip cities whose province_id does not exist in State table.",
        )

    def handle(self, *args, **options):
        file_path = Path(options["file"])
        if not file_path.exists():
            self.stderr.write(self.style.ERROR(f"File not found: {file_path}"))
            return

        with file_path.open(encoding="utf-8") as f:
            data = orjson.loads(f.read())

        self.stdout.write(f"Loaded {len(data)} cities from {file_path}")

        dry_run = options["dry_run"]
        skip_missing = options["skip_missing_states"]
        now = timezone.now()

        # نگاشت province_id -> state.id
        province_ids = {c["province_id"] for c in data}
        valid_states = set(
            State.objects.filter(id__in=province_ids).values_list("id", flat=True)
        )
        missing = province_ids - valid_states

        if missing:
            msg = f"Missing states for province_id(s): {sorted(missing)}"
            if skip_missing:
                self.stdout.write(self.style.WARNING(msg + " -> skipping"))
            else:
                self.stderr.write(self.style.ERROR(msg))
                self.stderr.write(
                    "Run `sync_state` first, or pass --skip-missing-states."
                )
                return

        # dedupe بر اساس id (بعضی idها ممکن است تکراری باشند)
        seen = set()
        unique_cities = []
        for c in data:
            cid = c["id"]
            if cid in seen:
                self.stdout.write(
                    self.style.WARNING(
                        f"Duplicate city id skipped: {cid} ({c['name']})"
                    )
                )
                continue
            seen.add(cid)
            unique_cities.append(c)

        self.stdout.write(f"Unique cities to process: {len(unique_cities)}")

        existing = {
            c.id: c
            for c in City.objects.filter(id__in=[c["id"] for c in unique_cities])
        }

        to_create = []
        to_update = []

        for item in unique_cities:
            cid = item["id"]
            name = item["name"].strip()
            state_id = item["province_id"]

            if state_id not in valid_states:
                if skip_missing:
                    continue
                self.stderr.write(
                    self.style.ERROR(
                        f"City {cid} ({name}) references unknown state_id={state_id}"
                    )
                )
                return

            if cid in existing:
                obj = existing[cid]
                changed = False
                if obj.name != name:
                    obj.name = name
                    changed = True
                if obj.state_id != state_id:
                    obj.state_id = state_id
                    changed = True
                if not obj.is_active:
                    obj.is_active = True
                    changed = True
                if changed:
                    obj.updated_at = now
                    to_update.append(obj)
            else:
                to_create.append(
                    City(
                        name=name,
                        state_id=state_id,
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
                City.objects.bulk_create(to_create, batch_size=1000)
            if to_update:
                City.objects.bulk_update(
                    to_update,
                    ["name", "state_id", "is_active", "updated_at"],
                    batch_size=1000,
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. created={len(to_create)}, updated={len(to_update)}"
            )
        )
