# apps/chat_app/services.py
from channels.db import database_sync_to_async
from django.db.models import Q

from apps.chat_app.models import (
    ConversationParticipant,
    Message,
    UserBlock,
    Conversation,
    ChatTypeChoices,
)


@database_sync_to_async
def is_user_participant(conversation_id: int, user_id: int) -> bool:
    """بررسی اینکه آیا این کاربر عضو این گفتگو است یا نه"""
    return ConversationParticipant.objects.filter(
        conversation_id=conversation_id, user_id=user_id
    ).exists()


@database_sync_to_async
def create_chat_message(conversation_id: int, sender_user_id, content):
    message = Message.objects.create(
        conversation_id=conversation_id, sender_user_id=sender_user_id, content=content
    )
    return {
        "id": message.id,
        "conversation_id": message.conversation_id,
        "sender_user_id": message.sender_user_id,
        "content": message.content,
        "created_at": message.created_at.isoformat()
        if hasattr(message, "created_at")
        else None,
    }


def is_blocked_between(user_a_id: int, user_b_id: int) -> bool:
    """بررسی اینکه آیا ارتباط بلاکی دوطرفه بین دو کاربر وجود دارد یا خیر"""
    return UserBlock.objects.filter(
        Q(blocker_user_id=user_a_id, blocked_user_id=user_b_id)
        | Q(blocker_user_id=user_b_id, blocked_user_id=user_a_id)
    ).exists()


def can_send_message_in_conversation(conversation_id: int, sender_user_id: int) -> bool:
    """بررسی مجاز بودن ارسال پیام با توجه به نوع گفت‌وگو و وضعیت بلاک"""
    conversation = Conversation.objects.get(id=conversation_id)

    # در چت مستقیم (DIRECT) نباید هیچ‌کدام دیگری را بلاک کرده باشند
    if conversation.chat_type == ChatTypeChoices.DIRECT:
        other_participant = (
            ConversationParticipant.objects.filter(conversation_id=conversation.id)
            .exclude(user=sender_user_id)
            .first()
        )

        if other_participant and is_blocked_between(
            sender_user_id, other_participant.user_id
        ):
            return False
    return True
