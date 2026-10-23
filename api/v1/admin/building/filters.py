from django_filters.rest_framework import FilterSet

from apps.building_app.models import (
    Neighborhood,
    Building,
    BuildingUnit,
    BuildingMembership,
    ParkingReservation,
    SupportTicket,
    BuildingChargePeriod,
    UnitCharge,
)


class NeighborhoodFilter(FilterSet):
    class Meta:
        model = Neighborhood
        fields = {
            "name": ["icontains"],
        }


class BuildingFilter(FilterSet):
    class Meta:
        model = Building
        fields = ("creator_user_id", "city_id", "neighborhood_id", "name")


class BuildingMembershipFilter(FilterSet):
    class Meta:
        model = BuildingMembership
        fields = ("unit_id", "user_id")


class ParkingReservationFilter(FilterSet):
    class Meta:
        model = ParkingReservation
        fields = ("status",)


class SupportTicketFilter(FilterSet):
    class Meta:
        model = SupportTicket
        fields = ("status", "category")


class BuildingChargePeriodFilter(FilterSet):
    class Meta:
        model = BuildingChargePeriod
        fields = ("period_type",)


class UnitChargeFilter(FilterSet):
    class Meta:
        model = UnitCharge
        fields = ("status",)
