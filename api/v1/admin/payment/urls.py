from rest_framework.routers import SimpleRouter

from .views import UserWalletViewSet


app_name = 'v1_admin_payment'

router = SimpleRouter()

router.register('user_wallet', UserWalletViewSet)

urlpatterns = router.urls
