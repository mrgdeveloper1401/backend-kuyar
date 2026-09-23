from drf_spectacular.utils import extend_schema
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import GenericViewSet
from rest_framework.mixins import (
    ListModelMixin,
    RetrieveModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
)

from api.utils.paginations import CustomPagination
from api.v1.admin.chat.filters import ChatConversationFilter
from api.v1.admin.chat.serializers import (
    AdminConversationSerializer,
    AdminMessageSerializer,
    UpdateConversationSerializer,
    AdminUpdateMessageSerializer,
)
from apps.chat_app.models import Conversation, Message


@extend_schema(tags=["v1_chat"])
class ChatConversationViewSet(
    ListModelMixin,
    RetrieveModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
    GenericViewSet,
):
    """
    conversation
    """

    queryset = Conversation.objects.order_by("-id")
    serializer_class = AdminConversationSerializer
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    filterset_class = ChatConversationFilter

    def get_serializer_class(self):
        if self.action in ("update", "partial_update"):
            return UpdateConversationSerializer
        else:
            return AdminConversationSerializer


@extend_schema(tags=["v1_chat"])
class ChatMessageViewSet(
    ListModelMixin,
    RetrieveModelMixin,
    UpdateModelMixin,
    DestroyModelMixin,
    GenericViewSet,
):
    """
    message
    """

    serializer_class = AdminMessageSerializer
    pagination_class = CustomPagination

    def get_queryset(self):
        conversation_id = self.kwargs["conversation_pk"]

        get_obj = get_object_or_404(Conversation, id=conversation_id)

        return Message.objects.filter(conversation_id=get_obj.id).prefetch_related(
            "message_files"
        )

    def get_serializer_class(self):
        if self.action in ("update", "partial_update"):
            return AdminUpdateMessageSerializer
        else:
            return AdminMessageSerializer
