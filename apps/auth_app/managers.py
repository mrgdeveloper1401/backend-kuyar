from django.contrib.auth.models import UserManager as BaseUserManager
from django.db.models import Q


class UserManager(BaseUserManager):
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(Q(is_deleted=False) | Q(is_deleted__isnull=True))
        )
