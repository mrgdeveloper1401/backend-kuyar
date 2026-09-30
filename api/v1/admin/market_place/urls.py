from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter

from .views import (
    LocalCategoryViewSet,
    LocalBusinessViewSet,
    ConversationViewSet,
    ConversationMessageViewSet,
    ServiceRequestViewSet,
    ScheduleProposalViewSet,
    ServiceReviewViewSet,
    NeighborhoodNeighborViewSet,
    BusinessReferralViewSet,
)

app_name = "v1_admin_market_place"

router = SimpleRouter()

router.register("local_categories", LocalCategoryViewSet, basename="local_categories")
router.register("local_business", LocalBusinessViewSet, basename="local_business")
router.register(
    "neighborhood_neighborhood",
    NeighborhoodNeighborViewSet,
    basename="neighborhood_neighborhood",
)

business_router = NestedSimpleRouter(router, r"local_business", lookup="business")
business_router.register("conversation", ConversationViewSet, basename="conversation")
business_router.register("request", ServiceRequestViewSet, basename="request")
business_router.register("referral", BusinessReferralViewSet, basename="referral")

request_router = NestedSimpleRouter(business_router, r"request", lookup="request")
request_router.register("proposal", ScheduleProposalViewSet, basename="proposal")
request_router.register("review", ServiceReviewViewSet, basename="review")

conversation_router = NestedSimpleRouter(
    business_router, r"conversation", lookup="conversation"
)
conversation_router.register(
    "message", ConversationMessageViewSet, basename="conversation_message"
)

urlpatterns = (
    router.urls + business_router.urls + conversation_router.urls + request_router.urls
)
