from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet

from api.utils.paginations import CustomPagination
from api.v1.admin.core.serializers import ImageSerializer
from apps.core_app.models import Image


@extend_schema(tags=["v1_core"])
class ImageViewSet(ModelViewSet):
    queryset = Image.objects.order_by("-id")
    serializer_class = ImageSerializer
    pagination_class = CustomPagination
    permission_classes = (IsAdminUser,)

    def perform_create(self, serializer):
        serializer.save(upload_by_id=self.request.user.id)
