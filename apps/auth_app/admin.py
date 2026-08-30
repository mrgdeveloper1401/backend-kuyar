from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.db.models import Q
from django.http import HttpRequest
from django.utils.translation import gettext_lazy as _

from .models import User, UserAddress


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    search_fields = ("=phone", "=username")
    show_full_result_count = False
    list_display = (
        "phone",
        "username",
        "email",
        "is_active",
        "is_deleted",
        "id",
        "last_login",
        "created_at",
        "updated_at",
    )
    list_display_links = ("phone", "username", "email")
    list_per_page = 30
    ordering = ("-id",)
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (_("Personal info"), {"fields": ("first_name", "last_name", "email", "phone")}),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "email",
                    "usable_password",
                    "password1",
                    "password2",
                ),
            },
        ),
    )

    def get_queryset(self, request: HttpRequest):
        return (
            super()
            .get_queryset(request)
            .filter(Q(is_deleted__isnull=True) | Q(is_deleted=False))
        )


@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    show_full_result_count = False
