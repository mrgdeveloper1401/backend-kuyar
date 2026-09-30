from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet

from api.utils.paginations import CustomPagination
from api.v1.admin.market_place.filters import LocalBusinessFilter
from api.v1.admin.market_place.serializers import LocalCategorySerializer, LocalBusinessSerializer
from apps.marketplace_app.models import LocalServiceCategory, LocalBusiness


@extend_schema(tags=['v1_admin_market_place'])
class LocalCategoryViewSet(ModelViewSet):
    serializer_class = LocalCategorySerializer
    permission_classes = (IsAdminUser,)
    queryset = LocalServiceCategory.objects.order_by('-id')
    pagination_class = CustomPagination


@extend_schema(tags=['v1_admin_market_place'])
class LocalBusinessViewSet(ModelViewSet):
    serializer_class = LocalBusinessSerializer
    permission_classes = (IsAdminUser,)
    queryset = LocalBusiness.objects.order_by('-id')
    filterset_class = LocalBusinessFilter
    pagination_class = CustomPagination
