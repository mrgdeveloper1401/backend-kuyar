from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.db.models import Q, QuerySet
from django.http import HttpRequest
from django.utils.translation import gettext_lazy as _

from .models import User, UserAddress, UserVerify


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    search_fields = ("=phone", "=username")
    show_full_result_count = False
    list_display = (
        "phone",
        "username",
        "email",
        "is_active",
        "is_verified",
        "id",
        "last_login",
        "created_at",
        "updated_at",
    )
    list_display_links = ("phone", "username", "email")
    list_per_page = 30
    ordering = ("-id",)
    readonly_fields = ("last_login", "date_joined")
    list_editable = ("is_active", "is_verified")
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
                    "is_verified",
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
    list_display = (
        "id",
        "city_id",
        "state_id",
        "user_id",
        "title",
        "postal_code",
        "latitude",
        "longitude",
    )
    list_per_page = 30
    list_display_links = list_display


@admin.register(UserVerify)
class UserVerifyAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user_id",
        "user_phone",
        "nation_code",
        "is_verify_phone_and_nation_code",
        "created_at",
        "updated_at",
    )
    list_display_links = list_display
    list_per_page = 30
    list_filter = ("is_verify_phone_and_nation_code", "created_at", "updated_at")
    raw_id_fields = ("user",)
    show_full_result_count = False
    search_fields = ("=user__phone", "=user_id")
    search_help_text = _(
        "برای جست و جو میتوانید از شماره تلفن یا ای دی کاربر استفاده کنید"
    )
    list_select_related = ("user",)

    def user_phone(self, obj):
        return obj.user.phone

    user_phone.short_description = _("Phone Number")

    def get_queryset(self, request: HttpRequest) -> QuerySet:
        fields = (
            "user__phone",
            "nation_code",
            "is_verify_phone_and_nation_code",
            "created_at",
            "updated_at",
        )
        return super().get_queryset(request).only(*fields)
