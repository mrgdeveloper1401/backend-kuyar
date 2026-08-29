# apps/core_app/managers.py
from django.db import models
from django.utils import timezone

from django.db.models import QuerySet, Q


class SoftDeleteQuerySet(QuerySet):
    def delete(self):
        return super().update(is_deleted=True, deleted_at=timezone.now())

    def hard_delete(self):
        """حذف واقعی از دیتابیس (فقط وقتی واقعاً لازم است)."""
        return super().delete()


class SoftManager(models.Manager):
    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(
            Q(is_deleted=False) | Q(is_deleted__isnull=True)
        )

    def deleted_only(self):
        """فقط رکوردهای soft-deleted. شده"""
        return SoftDeleteQuerySet(self.model, using=self._db).filter(is_deleted=True)

    def with_deleted(self):
        """همه رکوردها، حتی حذف‌شده‌ها."""
        return SoftDeleteQuerySet(self.model, using=self._db)
