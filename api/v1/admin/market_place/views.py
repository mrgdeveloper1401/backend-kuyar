from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet, GenericViewSet
from rest_framework.mixins import (
    ListModelMixin,
    RetrieveModelMixin,
    DestroyModelMixin,
    UpdateModelMixin,
)

from api.utils.paginations import CustomPagination
from api.v1.admin.market_place.filters import (
    LocalBusinessFilter,
    RequestFilter,
    ScheduleProposalFilter,
)
from api.v1.admin.market_place.serializers import (
    LocalCategorySerializer,
    LocalBusinessSerializer,
    LocalConversationSerializer,
    ServiceMessageSerializer,
    ServiceRequestSerializer,
    ScheduleProposalSerializer,
    ServiceReviewSerializer,
    NeighborhoodNeighborSerializer,
    BusinessReferralSerializer,
)
from apps.marketplace_app.models import (
    LocalServiceCategory,
    LocalBusiness,
    ServiceConversation,
    ServiceMessage,
    ServiceRequest,
    ScheduleProposal,
    ServiceReview,
    NeighborhoodNeighbor,
    BusinessReferral,
)


@extend_schema(tags=["v1_admin_market_place"])
class LocalCategoryViewSet(ModelViewSet):
    serializer_class = LocalCategorySerializer
    permission_classes = (IsAdminUser,)
    queryset = LocalServiceCategory.objects.order_by("-id")
    pagination_class = CustomPagination


@extend_schema(tags=["v1_admin_market_place"])
class LocalBusinessViewSet(ModelViewSet):
    serializer_class = LocalBusinessSerializer
    permission_classes = (IsAdminUser,)
    queryset = LocalBusiness.objects.order_by("-id")
    filterset_class = LocalBusinessFilter
    pagination_class = CustomPagination


@extend_schema(tags=["v1_admin_market_place"])
class ConversationViewSet(
    ListModelMixin,
    RetrieveModelMixin,
    DestroyModelMixin,
    UpdateModelMixin,
    GenericViewSet,
):
    serializer_class = LocalConversationSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination

    def get_queryset(self):
        business_id = self.kwargs.get("business_pk")
        return ServiceConversation.objects.filter(business_id=business_id).order_by(
            "-id"
        )


@extend_schema(tags=["v1_admin_market_place"])
class ConversationMessageViewSet(
    ListModelMixin,
    RetrieveModelMixin,
    DestroyModelMixin,
    UpdateModelMixin,
    GenericViewSet,
):
    serializer_class = ServiceMessageSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination

    def get_queryset(self):
        conversation_id = self.kwargs.get("conversation_pk")
        return ServiceMessage.objects.filter(conversation_id=conversation_id).order_by(
            "id"
        )


@extend_schema(tags=["v1_admin_market_place"])
class ServiceRequestViewSet(ModelViewSet):
    serializer_class = ServiceRequestSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = RequestFilter

    def get_queryset(self):
        business_id = self.kwargs.get("business_pk")
        return ServiceRequest.objects.filter(business_id=business_id).order_by("-id")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["business_id"] = self.kwargs.get("business_pk")
        return context


@extend_schema(tags=["v1_admin_market_place"])
class ScheduleProposalViewSet(ModelViewSet):
    serializer_class = ScheduleProposalSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = ScheduleProposalFilter

    def get_queryset(self):
        request_id = self.kwargs.get("request_pk")
        return ScheduleProposal.objects.filter(request_id=request_id).order_by("id")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request_id"] = self.kwargs.get("request_pk")
        return context


@extend_schema(tags=["v1_admin_market_place"])
class ServiceReviewViewSet(ModelViewSet):
    serializer_class = ServiceReviewSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination

    def get_queryset(self):
        request_id = self.kwargs.get("request_pk")
        return ServiceReview.objects.filter(request_id=request_id).order_by("-id")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request_id"] = self.kwargs.get("request_pk")
        return context


@extend_schema(tags=["v1_admin_market_place"])
class NeighborhoodNeighborViewSet(ModelViewSet):
    serializer_class = NeighborhoodNeighborSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    queryset = NeighborhoodNeighbor.objects.order_by("-id")


@extend_schema(tags=["v1_admin_market_place"])
class BusinessReferralViewSet(ModelViewSet):
    serializer_class = BusinessReferralSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination

    def get_queryset(self):
        business_id = self.kwargs.get("business_pk")
        return BusinessReferral.objects.filter(business_id=business_id).order_by("id")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["business_id"] = self.kwargs.get("business_pk")
        return context
