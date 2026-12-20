from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import State, City, Image, SiteMap, PublicNotification


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30
    list_display = ("id", "name")
    list_display_links = list_display


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_per_page = 30
    show_full_result_count = False
    raw_id_fields = ("state",)
    list_display = ("id", "name", "state_id")
    list_display_links = list_display
    search_fields = ("=id",)
    search_help_text = _("برای جست و جو میتوانید از شناسه شهر استفاده کنید")


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_per_page = 30
    show_full_result_count = False
    list_display = ("id", "upload_by_id", "image_size", "created_at", "updated_at")
    list_filter = ("created_at", "updated_at")
    list_display_links = list_display
    readonly_fields = ("converted_image",)


@admin.register(SiteMap)
class SiteMapAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "priority",
        "last_modified",
        "created_at",
        "updated_at",
        "is_active",
    )
    list_display_links = list_display
    list_per_page = 30
    show_full_result_count = False
    list_filter = ("is_active",)


@admin.register(PublicNotification)
class PublicNotificationAdmin(admin.ModelAdmin):
    list_per_page = 30
    list_display = (
        "id",
        "title",
        "building_id",
        "neighborhood_id",
        "is_active",
        "created_at",
        "updated_at",
    )
    list_display_links = ("id", "title")
    list_editable = ("is_active",)
    list_filter = ("is_active",)
