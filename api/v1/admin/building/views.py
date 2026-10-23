from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet
from rest_framework.mixins import (
    ListModelMixin,
    RetrieveModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
)
from rest_framework.viewsets import GenericViewSet

from api.utils.paginations import CustomPagination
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
from .filters import (
    NeighborhoodFilter,
    BuildingFilter,
    BuildingMembershipFilter,
    ParkingReservationFilter,
    SupportTicketFilter,
    BuildingChargePeriodFilter,
    UnitChargeFilter,
)
from .serializers import (
    RedFlagSerializer,
    NeighborhoodSerializer,
    BuildingSerializer,
    BuildingUnitSerializer,
    BuildingMembershipSerializer,
    ParkingSettingSerializer,
    ParkingReservationSerializer,
    SupportTicketSerializer,
    SupportTicketMessageSerializer,
    BuildingChargePeriodSerializer,
    UnitChargeSerializer,
)


@extend_schema(tags=["v1_admin_building"])
class RedFlagViewSet(ModelViewSet):
    queryset = RedFlag.objects.all().order_by("-id")
    serializer_class = RedFlagSerializer
    permission_classes = (IsAdminUser,)
    # pagination_class = CustomPagination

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


@extend_schema(tags=["v1_admin_building"])
class NeighborhoodViewSet(ModelViewSet):
    queryset = Neighborhood.objects.all().order_by("-id")
    serializer_class = NeighborhoodSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = NeighborhoodFilter


@extend_schema(tags=["v1_admin_building"])
class BuildingViewSet(ModelViewSet):
    queryset = Building.objects.all().order_by("-id")
    serializer_class = BuildingSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = BuildingFilter


@extend_schema(tags=["v1_admin_building"])
class BuildingUnitViewSet(ModelViewSet):
    serializer_class = BuildingUnitSerializer
    permission_classes = (IsAdminUser,)
    # pagination_class = CustomPagination

    def get_queryset(self):
        building_id = int(self.kwargs.get("building_pk"))
        return (
            BuildingUnit.objects.all().order_by("-id").filter(building_id=building_id)
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["building_id"] = int(self.kwargs.get("building_pk"))
        return context


@extend_schema(tags=["v1_admin_building"])
class BuildingMembershipViewSet(ModelViewSet):
    serializer_class = BuildingMembershipSerializer
    permission_classes = (IsAdminUser,)
    # pagination_class = CustomPagination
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


@extend_schema(tags=["v1_admin_building"])
class ParkingSettingViewSet(ModelViewSet):
    permission_classes = (IsAdminUser,)
    serializer_class = ParkingSettingSerializer
    # pagination_class = CustomPagination

    def get_queryset(self):
        unit_id = self.kwargs.get("building_unit_pk")
        return BuildingParkingSetting.objects.filter(unit_id=unit_id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["unit_id"] = self.kwargs.get("building_unit_pk")
        return context


@extend_schema(tags=["v1_admin_building"])
class ParkingReservationViewSet(
    ListModelMixin,
    RetrieveModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
    GenericViewSet,
):
    permission_classes = (IsAdminUser,)
    serializer_class = ParkingReservationSerializer
    pagination_class = CustomPagination
    filterset_class = ParkingReservationFilter

    def get_queryset(self):
        unit_id = self.kwargs.get("building_unit_pk")
        return ParkingReservation.objects.filter(unit_id=unit_id).order_by("-id")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["unit_id"] = self.kwargs.get("building_unit_pk")
        return context


# TODO, move into other app, for microservice
@extend_schema(tags=["v1_admin_building"])
class SupportTicketViewSet(ListModelMixin, RetrieveModelMixin, GenericViewSet):
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    queryset = SupportTicket.objects.order_by("-id")
    filterset_class = SupportTicketFilter
    serializer_class = SupportTicketSerializer


@extend_schema(tags=["v1_admin_building"])
class SupportTicketMessageViewSet(ModelViewSet):
    permission_classes = (IsAdminUser,)
    serializer_class = SupportTicketMessageSerializer
    pagination_class = CustomPagination

    def get_queryset(self):
        ticket_id = self.kwargs.get("support_ticket_pk")
        return SupportTicketMessage.objects.filter(ticket_id=ticket_id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["ticket_id"] = self.kwargs.get("support_ticket_pk")
        return context


@extend_schema(tags=["v1_admin_building"])
class BuildingChargePeriodViewSet(ModelViewSet):
    serializer_class = BuildingChargePeriodSerializer
    permission_classes = (IsAdminUser,)
    queryset = BuildingChargePeriod.objects.order_by("-id")
    pagination_class = CustomPagination
    filterset_class = BuildingChargePeriodFilter


@extend_schema(tags=["v1_admin_building"])
class UnitChargeViewSet(ModelViewSet):
    serializer_class = UnitChargeSerializer
    permission_classes = (IsAdminUser,)
    filterset_class = UnitChargeFilter
    pagination_class = CustomPagination

    def get_queryset(self):
        period_id = self.kwargs.get("period_pk")
        return UnitCharge.objects.filter(period_id=period_id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["period_id"] = self.kwargs.get("period_pk")
        return context
