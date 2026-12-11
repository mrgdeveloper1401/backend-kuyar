# api/v1/admin/chat/views.py
from drf_spectacular.utils import extend_schema
from rest_framework.mixins import CreateModelMixin, ListModelMixin, RetrieveModelMixin
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet, GenericViewSet

from api.utils.paginations import CustomPagination
from api.v1.admin.chat.filters import ChatConversationFilter
from api.v1.admin.chat.serializers import (
    AdminConversationSerializer,
    AdminMessageSerializer,
    UpdateConversationSerializer,
    AdminUpdateMessageSerializer,
    UploadFileSerializer,
)
from apps.chat_app.models import Conversation, Message, UploadFile


@extend_schema(tags=["v1_chat"])
class ChatConversationViewSet(ModelViewSet):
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
class ChatMessageViewSet(ModelViewSet):
    """
    message
    """

    serializer_class = AdminMessageSerializer
    pagination_class = CustomPagination

    def get_queryset(self):
        conversation_id = self.kwargs["conversation_pk"]
        return (
            Message.objects.filter(conversation_id=conversation_id)
            .prefetch_related("message_files")
            .order_by("id")
        )

    def get_serializer_class(self):
        if self.action in ("update", "partial_update"):
            return AdminUpdateMessageSerializer
        else:
            return AdminMessageSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["conversation_id"] = self.kwargs["conversation_pk"]
        return context


@extend_schema(tags=["v1_chat"])
class UploadFileChatViewSet(
    CreateModelMixin, ListModelMixin, RetrieveModelMixin, GenericViewSet
):
    serializer_class = UploadFileSerializer
    permission_classes = (IsAdminUser,)
    queryset = (
        UploadFile.objects.filter(is_active=True)
        .defer("is_deleted", "deleted_at")
        .order_by("-id")
    )
    pagination_class = CustomPagination
