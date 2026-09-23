from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter

from .views import UserViewSet, UserAddressViewSet, UserVerifyViewSet

router = SimpleRouter()
router.register("users", UserViewSet, basename="user")

user_router = NestedSimpleRouter(router, r"users", lookup="user")
user_router.register("user_address", UserAddressViewSet, basename="user-addresses")
user_router.register("user_verify", UserVerifyViewSet, basename="user-verification")

app_name = "v1_admin_auth"
urlpatterns = router.urls + user_router.urls
