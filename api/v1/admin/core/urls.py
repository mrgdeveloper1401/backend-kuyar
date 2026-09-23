from rest_framework.routers import SimpleRouter

from .views import ImageViewSet

app_name = "v1_admin_core"
router = SimpleRouter()
router.register("images", ImageViewSet, basename="image")

urlpatterns = router.urls
