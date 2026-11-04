from rest_framework.routers import SimpleRouter
from django.urls import path

from .views import (
    ImageViewSet,
    SiteMapViewSet,
    DashboardCountView,
    PublicNotificationViewSet,
    SendUserGroupNotificationView,
)

app_name = "v1_admin_core"
router = SimpleRouter()
router.register("images", ImageViewSet, basename="image")
router.register("site_map", SiteMapViewSet, basename="site_map")
router.register(
    "public_notifications", PublicNotificationViewSet, basename="public_notification"
)

urlpatterns = [
    path("dashboard_count", DashboardCountView.as_view(), name="dashboard_count"),
    path(
        "create_user_group_notification",
        SendUserGroupNotificationView.as_view(),
        name="user_group_notification",
    ),
] + router.urls
