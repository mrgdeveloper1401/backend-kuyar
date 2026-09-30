from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet

from api.v1.admin.market_place.serializers import LocalCategorySerializer
from apps.marketplace_app.models import LocalServiceCategory


class LocalCategoryViewSet(ModelViewSet):
    serializer_class = LocalCategorySerializer
    permission_classes = (IsAdminUser,)
    queryset = LocalServiceCategory.objects.order_by('-id')
