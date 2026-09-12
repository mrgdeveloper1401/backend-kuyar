from django.contrib import admin
from django.db.models import QuerySet

from .models import Building, BuildingUnit, BuildingMembership


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_display = (
        "id",
        "creator_user_id",
        "city_id",
        # "neighborhood_id",
        "total_floors",
        "total_units",
    )
    list_display_links = list_display
    list_per_page = 30


@admin.register(BuildingUnit)
class BuildingUnitAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    raw_id_fields = ("building",)
    list_select_related = ("building",)
    list_display = ("id", "unit_number", "floor", "created_at")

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
