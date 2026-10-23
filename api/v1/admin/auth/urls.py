from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter
from django.urls import path

from .views import (
    UserViewSet,
    UserAddressViewSet,
    UserVerifyViewSet,
    UserNotificationViewSet,
    UserPhoneView,
)

router = SimpleRouter()
router.register("users", UserViewSet, basename="user")

user_router = NestedSimpleRouter(router, r"users", lookup="user")
user_router.register("user_address", UserAddressViewSet, basename="user-addresses")
user_router.register("user_verify", UserVerifyViewSet, basename="user-verification")
user_router.register(
    "notification", UserNotificationViewSet, basename="user-notification"
)

app_name = "v1_admin_auth"
urlpatterns = (
    [
        path("user_list", UserPhoneView.as_view(), name="user_list_by_phone"),
    ]
    + router.urls
    + user_router.urls
)
