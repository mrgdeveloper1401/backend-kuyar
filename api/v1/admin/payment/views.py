from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework.mixins import ListModelMixin, RetrieveModelMixin, UpdateModelMixin
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import GenericViewSet, ModelViewSet
from rest_framework.filters import OrderingFilter

from api.utils.paginations import CustomPagination
from api.v1.admin.payment.filters import (
    UserWalletFilter,
    PaymentTransactionFilter,
    ReportPaymentTransactionFilter,
)
from api.v1.admin.payment.serializers import (
    UpdateUserWalletSerializer,
    UserWalletSerializer,
    PaymentTransactionSerializer,
    ReportPaymentTransactionSerializer,
)
from apps.payment_app.models import WalletAccount, PaymentTransaction


@extend_schema(tags=["v1_admin_payment"])
class UserWalletViewSet(
    ListModelMixin, RetrieveModelMixin, UpdateModelMixin, GenericViewSet
):
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    queryset = WalletAccount.objects.order_by("-id")
    ordering_fields = ("id", "balance")
    filterset_class = UserWalletFilter
    filter_backends = (DjangoFilterBackend, OrderingFilter)

    def get_serializer_class(self):
        if self.action in ("update", "partial_update"):
            return UpdateUserWalletSerializer
        else:
            return UserWalletSerializer


@extend_schema(tags=["v1_admin_payment"])
class PaymentTransactionViewSet(ModelViewSet):
    serializer_class = PaymentTransactionSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = PaymentTransactionFilter

    def get_queryset(self):
        wallet_id = self.kwargs["wallet_pk"]
        return PaymentTransaction.objects.filter(account_id=wallet_id).order_by("id")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["wallet_id"] = self.kwargs["wallet_pk"]
        return context


@extend_schema(tags=["v1_admin_payment"])
class ReportPaymentTransactionViewSet(ListModelMixin, GenericViewSet):
    serializer_class = ReportPaymentTransactionSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = ReportPaymentTransactionFilter
    queryset = PaymentTransaction.objects.order_by("-id")
