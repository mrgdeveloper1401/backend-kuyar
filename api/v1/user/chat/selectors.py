# api/v1/user/chat/selectors.py
from django.db.models import QuerySet
from django.db.models.query import Prefetch

from apps.chat_app.models import Message, ConversationParticipant, MessageFiles


def is_user_participant(conversation_id: int, user_id: int) -> bool:
    """بررسی اینکه آیا این کاربر عضو این گفتگو است یا نه"""
    return ConversationParticipant.objects.filter(
        conversation_id=conversation_id, user_id=user_id
    ).exists()


def get_conversation_messages_for_user(
    conversation_id: int, current_user_id: int
) -> QuerySet[Message]:
    # اول مطمئن می‌شویم کاربر جاری دسترسی دارد و عضو این گفت‌وگو است
    is_participant = is_user_participant(
        conversation_id=conversation_id, user_id=current_user_id
    )
    if not is_participant:
        return Message.objects.none()

    messages = (
        Message.objects.filter(is_active=True, conversation_id=conversation_id)
        .order_by("-created_at")
        .prefetch_related(
            Prefetch(
                "message_files",
                queryset=MessageFiles.objects.filter(is_active=True).only(
                    "message_id", "media_type", "message_file"
                ),
            )
        )
    )
    return messages
