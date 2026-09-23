from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter

from .views import ChatConversationViewSet, ChatMessageViewSet

app_name = "v1_admin_chat"

router = SimpleRouter()
router.register("conversation", ChatConversationViewSet)

conversation_router = NestedSimpleRouter(router, r"conversation", lookup="conversation")
conversation_router.register("message", ChatMessageViewSet, basename="message")

urlpatterns = router.urls + conversation_router.urls
