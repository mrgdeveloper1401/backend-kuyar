from rest_framework.mixins import ListModelMixin, RetrieveModelMixin, UpdateModelMixin
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import GenericViewSet

from api.utils.paginations import CustomPagination
from api.v1.admin.payment.serializers import UpdateUserWalletSerializer, UserWalletSerializer
from apps.payment_app.models import UserWallet


class UserWalletViewSet(ListModelMixin, RetrieveModelMixin, UpdateModelMixin, GenericViewSet):
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    queryset = UserWallet.objects.order_by('-id')
    ordering_fields = ("id", 'amount')

    def get_serializer_class(self):
        if self.action in ("update", "partial_update"):
            return UpdateUserWalletSerializer
        else:
            return UserWalletSerializer
