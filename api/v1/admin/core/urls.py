from rest_framework.routers import SimpleRouter

from .views import ImageViewSet, SiteMapViewSet

app_name = "v1_admin_core"
router = SimpleRouter()
router.register("images", ImageViewSet, basename="image")
router.register('site_map', SiteMapViewSet, basename="site_map")

urlpatterns = router.urls
