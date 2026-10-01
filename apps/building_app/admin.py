from django.contrib import admin
from django.db.models import QuerySet
from django.utils import timezone
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import (
    Building,
    BuildingUnit,
    BuildingMembership,
    RedFlag,
    SeverityChoices,
    Neighborhood,
    SupportTicketMessage,
    SupportTicket,
    ParkingReservation,
    BuildingParkingSetting,
    BuildingChargePeriod,
    UnitCharge,
)


def severity_badge(severity):
    """نمایش شدت به صورت رنگ‌بندی شده."""
    colors = {
        SeverityChoices.LOW: "#2e7d32",  # سبز
        SeverityChoices.MEDIUM: "#f9a825",  # زرد
        SeverityChoices.HIGH: "#ef6c00",  # نارنجی
        SeverityChoices.CRITICAL: "#c62828",  # قرمز
    }
    labels = {
        SeverityChoices.LOW: _("کم"),
        SeverityChoices.MEDIUM: _("متوسط"),
        SeverityChoices.HIGH: _("زیاد"),
        SeverityChoices.CRITICAL: _("بحرانی"),
    }
    color = colors.get(severity, "#666")
    label = labels.get(severity, "—")
    return format_html(
        '<span style="background:{};color:#fff;padding:2px 8px;'
        'border-radius:10px;font-size:11px;">{}</span>',
        color,
        label,
    )


def status_badge(is_reviewed, is_valid):
    """نمایش وضعیت بررسی."""
    if not is_reviewed:
        return format_html(
            '<span style="background:#607d8b;color:#fff;padding:2px 8px;'
            'border-radius:10px;font-size:11px;">{}</span>',
            _("در انتظار بررسی"),
        )
    if is_valid is True:
        return format_html(
            '<span style="background:#2e7d32;color:#fff;padding:2px 8px;'
            'border-radius:10px;font-size:11px;">{}</span>',
            _("تایید شده"),
        )
    if is_valid is False:
        return format_html(
            '<span style="background:#c62828;color:#fff;padding:2px 8px;'
            'border-radius:10px;font-size:11px;">{}</span>',
            _("رد شده"),
        )
    return "—"


@admin.register(Neighborhood)
class NeighborhoodAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "lat", "lng")
    list_display_links = list_display
    list_per_page = 20
    show_full_result_count = False
    search_fields = ("name",)
    search_help_text = _("برای جست و جو میتواند از نام محله استفاده کنید")


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_display = (
        "id",
        "name",
        "creator_user_id",
        "city_id",
        "neighborhood_id",
        "total_floors",
        "total_units",
    )
    list_display_links = list_display
    list_per_page = 30
    raw_id_fields = ("neighborhood",)
    search_fields = ("=id",)
    search_help_text = _("برای جست و جو میتوانید از ایدی ساختمان استفاده کنید")


@admin.register(BuildingUnit)
class BuildingUnitAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    raw_id_fields = ("building",)
    list_select_related = ("building",)
    list_display = (
        "id",
        "unit_number",
        "building_name",
        "building_id",
        "floor",
        "created_at",
    )
    list_display_links = list_display
    search_fields = ("=building__id",)
    search_help_text = _("برای جست و جو میتوانید از ایدی ساختمان استفاده کنید")

    def building_name(self, obj):
        return obj.building.name

    building_name.short_description = "نام ساختمان"

    def get_queryset(self, request) -> QuerySet:
        fields = (
            "building__name",
            "unit_number",
            "floor",
            "area_sqm",
            "is_active",
            "created_at",
            "updated_at",
        )
        return super().get_queryset(request).only(*fields)


@admin.register(BuildingMembership)
class BuildingMembershipAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    raw_id_fields = ("building", "unit")
    list_display = (
        "id",
        "user_id",
        "building_id",
        "unit_id",
        "role",
        "status",
        "created_at",
        "updated_at",
    )
    search_fields = ("=user_id",)
    search_help_text = "برای جست و جو میتوانید از ایدی کاربر استفاده کنید"
    list_display_links = list_display
    list_filter = ("status", "updated_at", "created_at")


@admin.register(RedFlag)
class RedFlagAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_display = (
        "id",
        "reporter_user_id",
        "reason",
        "severity_display",
        "status_display",
        "created_at",
        "is_reviewed",
    )
    list_filter = (
        "reason",
        "severity",
        "is_reviewed",
        "is_valid",
        ("created_at", admin.DateFieldListFilter),
    )
    search_fields = (
        "reporter_user_id",
        "description",
        "reviewed_by_user_id",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    list_per_page = 50
    date_hierarchy = "created_at"
    ordering = ("-id",)
    raw_id_fields = ("building",)

    fieldsets = (
        (
            _("اطلاعات گزارش"),
            {
                "fields": (
                    "reporter_user_id",
                    "building",
                    "reason",
                    "severity",
                    "description",
                )
            },
        ),
        (
            _("وضعیت بررسی"),
            {
                "fields": (
                    "is_reviewed",
                    "is_valid",
                    "reviewed_by_user_id",
                    "reviewed_at",
                )
            },
        ),
        (
            _("اطلاعات سیستمی"),
            {
                "classes": ("collapse",),
                "fields": (
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )

    @admin.display(description=_("شدت"), ordering="severity")
    def severity_display(self, obj):
        return severity_badge(obj.severity)

    @admin.display(description=_("وضعیت"), ordering="is_reviewed")
    def status_display(self, obj):
        return status_badge(obj.is_reviewed, obj.is_valid)

    # ── اکشن‌ها ──
    @admin.action(description=_("تایید موارد انتخاب‌شده"))
    def approve_flags(self, request, queryset):
        updated = queryset.update(
            is_reviewed=True,
            is_valid=True,
            reviewed_by_user_id=request.user.id,
            reviewed_at=timezone.now(),
        )
        self.message_user(request, _("%(n)s مورد تایید شد.") % {"n": updated})

    @admin.action(description=_("رد موارد انتخاب‌شده"))
    def reject_flags(self, request, queryset):
        updated = queryset.update(
            is_reviewed=True,
            is_valid=False,
            reviewed_by_user_id=request.user.id,
            reviewed_at=timezone.now(),
        )
        self.message_user(request, _("%(n)s مورد رد شد.") % {"n": updated})

    @admin.action(description=_("بازگشت به حالت «در انتظار بررسی»"))
    def reset_review(self, request, queryset):
        updated = queryset.update(
            is_reviewed=False,
            is_valid=None,
            reviewed_by_user_id=None,
            reviewed_at=None,
        )
        self.message_user(request, _("%(n)s مورد ریست شد.") % {"n": updated})

    actions = ["approve_flags", "reject_flags", "reset_review"]

    # ── فیلترهای سفارشی ──
    def get_search_results(self, request, queryset, search_term):
        queryset, use_distinct = super().get_search_results(
            request, queryset, search_term
        )
        return queryset, use_distinct


@admin.register(BuildingParkingSetting)
class BuildingParkingSettingAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    raw_id_fields = ("unit",)
    list_display = (
        "id",
        "unit_id",
        "default_spots_per_unit",
        "guest_spot_count",
        "is_active",
    )
    list_display_links = list_display


@admin.register(ParkingReservation)
class ParkingReservationAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    raw_id_fields = ("unit",)
    list_display = ("id", "unit_id", "reserver_user_id", "period", "status", "is_guest")
    list_display_links = list_display
    list_filter = ("status", "is_guest")
    search_fields = ("=reserver_user_id",)


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    raw_id_fields = ("unit",)
    list_display = (
        "id",
        "requester_user_id",
        "category",
        "status",
        "subject",
        "created_at",
    )
    list_display_links = list_display
    list_filter = ("category", "status")
    search_fields = ("=requester_user_id", "subject")


@admin.register(SupportTicketMessage)
class SupportTicketMessageAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    raw_id_fields = ("ticket",)
    list_display = ("id", "ticket_id", "author_user_id", "created_at")
    list_display_links = list_display
    list_filter = ("is_active",)


@admin.register(BuildingChargePeriod)
class BuildingChargePeriodAdmin(admin.ModelAdmin):
    list_per_page = 30
    show_full_result_count = False
    list_display = ("id", "title", "due_date", "is_active", "created_at", "updated_at")
    list_display_links = list_display
    list_filter = ("is_active",)


@admin.register(UnitCharge)
class UnitChargeAdmin(admin.ModelAdmin):
    pass
