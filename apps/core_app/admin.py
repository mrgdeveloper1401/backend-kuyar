from django.contrib import admin

from .models import State, City, Image


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    show_full_result_count = False
    list_per_page = 30


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_per_page = 30
    show_full_result_count = False


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_per_page = 30
    show_full_result_count = False
