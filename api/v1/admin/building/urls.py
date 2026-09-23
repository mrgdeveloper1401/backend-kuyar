from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter

from .views import (
    RedFlagViewSet,
    NeighborhoodViewSet,
    BuildingViewSet,
    BuildingUnitViewSet,
    BuildingMembershipViewSet,
)

router = SimpleRouter()
router.register("neighborhood", NeighborhoodViewSet, basename="neighborhood")
router.register("building", BuildingViewSet, basename="building")

building_router = NestedSimpleRouter(router, "building", lookup="building")
building_router.register("building_unit", BuildingUnitViewSet, basename="building_unit")
building_router.register("red_flag", RedFlagViewSet, basename="redflag")

building_unit_router = NestedSimpleRouter(
    building_router, "building_unit", lookup="building_unit"
)
building_unit_router.register(
    "building_membership", BuildingMembershipViewSet, basename="building_membership"
)

app_name = "v1_admin_building"

urlpatterns = router.urls + building_router.urls + building_unit_router.urls
