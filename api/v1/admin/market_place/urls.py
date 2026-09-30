from rest_framework.routers import SimpleRouter

from .views import LocalCategoryViewSet


app_name = 'v1_admin_market_place'

router = SimpleRouter()

router.register("local_categories", LocalCategoryViewSet, basename="local_categories")

urlpatterns = router.urls
