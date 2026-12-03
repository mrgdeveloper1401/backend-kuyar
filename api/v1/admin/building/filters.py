from django_filters.rest_framework import FilterSet, CharFilter

from apps.building_app.models import (
    Neighborhood,
    Building,
    BuildingMembership,
    ParkingReservation,
    SupportTicket,
    BuildingChargePeriod,
    UnitCharge,
)


class NeighborhoodFilter(FilterSet):
    name = CharFilter(field_name="name", lookup_expr="startswith")

    class Meta:
        model = Neighborhood
        fields = ("name",)


class BuildingFilter(FilterSet):
    name = CharFilter(field_name="name", lookup_expr="startswith")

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
