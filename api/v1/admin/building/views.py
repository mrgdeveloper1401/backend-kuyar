from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet

from api.utils.paginations import CustomPagination
from apps.building_app.models import (
    RedFlag,
    Neighborhood,
    Building,
    BuildingUnit,
    BuildingMembership,
)
from .filters import NeighborhoodFilter, BuildingFilter, BuildingMembershipFilter
from .serializers import (
    RedFlagSerializer,
    NeighborhoodSerializer,
    BuildingSerializer,
    BuildingUnitSerializer,
    BuildingMembershipSerializer,
)


@extend_schema(tags=["v1_building"])
class RedFlagViewSet(ModelViewSet):
    queryset = RedFlag.objects.all().order_by("-id")
    serializer_class = RedFlagSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination

    def get_queryset(self):
        building_id = int(self.kwargs.get("building_pk"))
        return RedFlag.objects.filter(building_id=building_id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["building_id"] = int(self.kwargs.get("building_pk"))
        return context

    def perform_update(self, serializer):
        serializer.save(
            reviewed_by_user_id=self.request.user.id,
            reviewed_at=timezone.now(),
            is_reviewed=True,
        )


@extend_schema(tags=["v1_building"])
class NeighborhoodViewSet(ModelViewSet):
    queryset = Neighborhood.objects.all().order_by("-id")
    serializer_class = NeighborhoodSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = NeighborhoodFilter


@extend_schema(tags=["v1_building"])
class BuildingViewSet(ModelViewSet):
    queryset = Building.objects.all().order_by("-id")
    serializer_class = BuildingSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = BuildingFilter


@extend_schema(tags=["v1_building"])
class BuildingUnitViewSet(ModelViewSet):
    serializer_class = BuildingUnitSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination

    def get_queryset(self):
        building_id = int(self.kwargs.get("building_pk"))
        return (
            BuildingUnit.objects.all().order_by("-id").filter(building_id=building_id)
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["building_id"] = int(self.kwargs.get("building_pk"))
        return context


@extend_schema(tags=["v1_building"])
class BuildingMembershipViewSet(ModelViewSet):
    serializer_class = BuildingMembershipSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = BuildingMembershipFilter

    def get_queryset(self):
        building_id = int(self.kwargs.get("building_pk"))
        return (
            BuildingMembership.objects.all()
            .order_by("-id")
            .filter(building_id=building_id)
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["building_id"] = int(self.kwargs.get("building_pk"))
        return context

    def perform_update(self, serializer):
        if serializer.validated_data["status"] == "APPROVED":
            serializer.validated_data["approved_by_user_id"] = self.request.user.id
            serializer.validated_data["approved_at"] = timezone.now()
        serializer.save()
