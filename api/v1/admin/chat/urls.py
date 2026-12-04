from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter

from .views import ChatConversationViewSet, ChatMessageViewSet, UploadFileChatViewSet

app_name = "v1_admin_chat"

router = SimpleRouter()
router.register(
    "conversation", ChatConversationViewSet, basename="building_conversation"
)
router.register('upload_file_chat', UploadFileChatViewSet, basename="upload_file_chat")

conversation_router = NestedSimpleRouter(router, r"conversation", lookup="conversation")
conversation_router.register("message", ChatMessageViewSet, basename="message")

urlpatterns = router.urls + conversation_router.urls
