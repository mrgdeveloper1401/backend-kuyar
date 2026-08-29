from django.contrib import admin

from .models import Building, BuildingUnit, BuildingMembership


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    pass


@admin.register(BuildingUnit)
class BuildingUnitAdmin(admin.ModelAdmin):
    pass


@admin.register(BuildingMembership)
class BuildingMembershipAdmin(admin.ModelAdmin):
    pass
