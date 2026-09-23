from rest_framework.serializers import ModelSerializer

from apps.building_app.models import (
    RedFlag,
    Neighborhood,
    Building,
    BuildingUnit,
    BuildingMembership,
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
