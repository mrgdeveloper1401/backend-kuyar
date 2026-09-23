from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet

from api.utils.paginations import CustomPagination
from api.v1.admin.auth.filters import UserFilter
from api.v1.admin.auth.serializers import (
    UserSerializer,
    UserAddressSerializer,
    UserVerifySerializer,
)
from apps.auth_app.models import User, UserAddress, UserVerify


@extend_schema(tags=["v1_users"])
class UserViewSet(ModelViewSet):
    queryset = User.objects.order_by("-id")
    serializer_class = UserSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = UserFilter


@extend_schema(tags=["v1_users"])
class UserAddressViewSet(ModelViewSet):
    queryset = UserAddress.objects.order_by("-id")
    serializer_class = UserAddressSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination

    def get_queryset(self):
        user_id = self.kwargs["user_pk"]
        return UserAddress.objects.filter(user_id=user_id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["user_id"] = self.kwargs["user_pk"]
        return context


@extend_schema(tags=["v1_users"])
class UserVerifyViewSet(ModelViewSet):
    queryset = UserVerify.objects.order_by("-id")
    serializer_class = UserVerifySerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination

    def get_queryset(self):
        user_id = self.kwargs["user_pk"]
        return UserVerify.objects.filter(user_id=user_id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["user_id"] = self.kwargs["user_pk"]
        return context
