from rest_framework.routers import SimpleRouter

from .views import LocalCategoryViewSet, LocalBusinessViewSet


app_name = 'v1_admin_market_place'

router = SimpleRouter()

router.register("local_categories", LocalCategoryViewSet, basename="local_categories")
router.register('local_business', LocalBusinessViewSet, basename="local_business")

urlpatterns = router.urls
