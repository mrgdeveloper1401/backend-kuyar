from drf_spectacular.utils import extend_schema_field
from rest_framework.exceptions import ValidationError, NotFound
from rest_framework.fields import SerializerMethodField, DateTimeField, BooleanField
from rest_framework.serializers import ModelSerializer

from apps.building_app.models import (
    RedFlag,
    Neighborhood,
    Building,
    BuildingUnit,
    BuildingMembership,
    BuildingParkingSetting,
    ParkingReservation,
    SupportTicket,
    SupportTicketMessage,
    BuildingChargePeriod,
    UnitCharge,
)


class RedFlagSerializer(ModelSerializer):
    class Meta:
        model = RedFlag
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = (
            "building",
            "is_reviewed",
            "reviewed_by_user_id",
            "reviewed_at",
        )

    def create(self, validated_data):
        building_id = self.context["building_id"]
        return RedFlag.objects.create(building_id=building_id, **validated_data)


class NeighborhoodSerializer(ModelSerializer):
    class Meta:
        model = Neighborhood
        exclude = ("is_deleted", "deleted_at")


class BuildingSerializer(ModelSerializer):
    class Meta:
        model = Building
        exclude = ("is_deleted", "deleted_at")


class BuildingUnitSerializer(ModelSerializer):
    class Meta:
        model = BuildingUnit
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("building",)

    def create(self, validated_data):
        building_id = self.context["building_id"]
        return BuildingUnit.objects.create(building_id=building_id, **validated_data)


class BuildingMembershipSerializer(ModelSerializer):
    class Meta:
        model = BuildingMembership
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("building", "unit", "approved_by_user_id", "approved_at")

    def create(self, validated_data):
        building_id = self.context["building_id"]
        return BuildingMembership.objects.create(
            building_id=building_id, **validated_data
        )


class ParkingSettingSerializer(ModelSerializer):
    class Meta:
        model = BuildingParkingSetting
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("unit",)

    def create(self, validated_data):
        unit_id = self.context.get("unit_id")

        if BuildingParkingSetting.objects.filter(unit_id=unit_id).exists():
            raise ValidationError("نمیتوان دو تا دیتا ساخت")

        return BuildingParkingSetting.objects.create(unit_id=unit_id, **validated_data)


class ParkingReservationSerializer(ModelSerializer):
    starts_at = SerializerMethodField()
    ends_at = SerializerMethodField()

    class Meta:
        model = ParkingReservation
        exclude = ("is_deleted", "deleted_at", "period")
        read_only_fields = ("unit",)

    @extend_schema_field(DateTimeField())
    def get_starts_at(self, obj):
        return obj.period.lower if obj.period else None

    @extend_schema_field(DateTimeField())
    def get_ends_at(self, obj):
        return obj.period.upper if obj.period else None


class SupportTicketSerializer(ModelSerializer):
    class Meta:
        model = SupportTicket
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("unit",)


class SupportTicketMessageSerializer(ModelSerializer):
    is_admin = BooleanField(read_only=True, source="")

    class Meta:
        model = SupportTicketMessage
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("ticket", "author_user_id")

    def create(self, validated_data):
        ticket_id = self.context.get("ticket_id")
        author_user_id = self.context.get("request").user.id

        return SupportTicketMessage.objects.create(
            ticket_id=ticket_id, author_user_id=author_user_id, **validated_data
        )


class BuildingChargePeriodSerializer(ModelSerializer):
    class Meta:
        model = BuildingChargePeriod
        exclude = ("is_deleted", "deleted_at")


class UnitChargeSerializer(ModelSerializer):
    class Meta:
        model = UnitCharge
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("period",)

    def create(self, validated_data):
        period_id = self.context.get("period_id")

        if not BuildingChargePeriod.objects.filter(
            id=period_id, is_active=True
        ).exists():
            raise NotFound()

        return UnitCharge.objects.create(period_id=period_id, **validated_data)
