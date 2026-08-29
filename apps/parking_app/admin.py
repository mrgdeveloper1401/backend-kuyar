from django.contrib import admin

from .models import ParkingSlot, ParkingReservation


@admin.register(ParkingSlot)
class ParkingSlotAdmin(admin.ModelAdmin):
    pass


@admin.register(ParkingReservation)
class ParkingReservationAdmin(admin.ModelAdmin):
    pass
