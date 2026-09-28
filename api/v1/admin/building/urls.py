from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter

from .views import (
    RedFlagViewSet,
    NeighborhoodViewSet,
    BuildingViewSet,
    BuildingUnitViewSet,
    BuildingMembershipViewSet,
    ParkingSettingViewSet,
    ParkingReservationViewSet,
    SupportTicketViewSet,
    SupportTicketMessageViewSet,
)

router = SimpleRouter()

router.register("neighborhood", NeighborhoodViewSet, basename="neighborhood")
router.register("building", BuildingViewSet, basename="building")
router.register("support_ticket", SupportTicketViewSet, basename="support_ticket")

building_router = NestedSimpleRouter(router, "building", lookup="building")
building_router.register("building_unit", BuildingUnitViewSet, basename="building_unit")
building_router.register("red_flag", RedFlagViewSet, basename="redflag")

building_unit_router = NestedSimpleRouter(
    building_router, "building_unit", lookup="building_unit"
)
building_unit_router.register(
    "building_membership", BuildingMembershipViewSet, basename="building_membership"
)
building_unit_router.register(
    "parking_setting", ParkingSettingViewSet, basename="parking_setting"
)
building_unit_router.register(
    "parking_reservation", ParkingReservationViewSet, basename="parking_reservation"
)

support_ticket_router = NestedSimpleRouter(
    router, "support_ticket", lookup="support_ticket"
)
support_ticket_router.register(
    "ticket_message", SupportTicketMessageViewSet, basename="support_ticket_message"
)

app_name = "v1_admin_building"

urlpatterns = (
    router.urls
    + building_router.urls
    + building_unit_router.urls
    + support_ticket_router.urls
)
