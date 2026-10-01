from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter

from .views import (
    UserWalletViewSet,
    PaymentTransactionViewSet,
    ReportPaymentTransactionViewSet,
)

app_name = "v1_admin_payment"

router = SimpleRouter()

router.register("user_wallet", UserWalletViewSet)
router.register(
    "report_transaction", ReportPaymentTransactionViewSet, basename="report_transaction"
)

user_wallet_router = NestedSimpleRouter(router, r"user_wallet", lookup="wallet")
user_wallet_router.register(
    "transaction", PaymentTransactionViewSet, basename="transaction"
)

urlpatterns = router.urls + user_wallet_router.urls
