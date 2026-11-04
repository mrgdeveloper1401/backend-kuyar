from drf_spectacular.utils import extend_schema
from rest_framework.status import HTTP_201_CREATED
from rest_framework.permissions import IsAdminUser
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response

from api.utils.paginations import CustomPagination
from api.v1.admin.core.serializers import (
    ImageSerializer,
    SiteMapSerializer,
    DashboardCountSerializer,
    PublicNotificationSerializer,
    SendUserGroupNotificationSerializer,
)
from apps.auth_app.models import User
from apps.building_app.models import Building
from apps.core_app.models import Image, SiteMap, PublicNotification
from apps.feed_app.models import Post
from apps.payment_app.models import PaymentTransaction


@extend_schema(tags=["v1_admin_core"])
class ImageViewSet(ModelViewSet):
    queryset = Image.objects.order_by("-id")
    serializer_class = ImageSerializer
    pagination_class = CustomPagination
    permission_classes = (IsAdminUser,)

    def perform_create(self, serializer):
        serializer.save(upload_by_id=self.request.user.id)


@extend_schema(tags=["v1_admin_core"])
class SiteMapViewSet(ModelViewSet):
    queryset = SiteMap.objects.order_by("id")
    serializer_class = SiteMapSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination


@extend_schema(tags=["v1_admin_core"])
class DashboardCountView(APIView):
    serializer_class = DashboardCountSerializer
    permission_classes = (IsAdminUser,)

    @property
    def count_data(self):
        return {
            "user_count": User.objects.count(),
            "payment_count": PaymentTransaction.objects.filter(
                status="SUCCESS"
            ).count(),
            "post_count": Post.objects.count(),
            "building_count": Building.objects.count(),
        }

    def get(self, request):
        serializer = self.serializer_class(self.count_data)
        return Response(serializer.data)


@extend_schema(tags=["v1_admin_core"])
class PublicNotificationViewSet(ModelViewSet):
    serializer_class = PublicNotificationSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    queryset = PublicNotification.objects.order_by("-id")


@extend_schema(tags=["v1_admin_core"])
class SendUserGroupNotificationView(APIView):
    permission_classes = (IsAdminUser,)
    serializer_class = SendUserGroupNotificationSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        created = serializer.save()
        return Response({"created_count": len(created)}, status=HTTP_201_CREATED)
