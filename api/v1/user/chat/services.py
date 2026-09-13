# api/v1/user/chat/services.py
from typing import Union

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction

from api.utils.exceptions import PermissionDenied
from apps.chat_app.models import Message, MessageFiles, ConversationParticipant


def broadcast_message_to_websocket(
    conversation_id: int, message_data: Union[dict, str]
):
    """
    ارسال پیام به گروه ردیس از کدهای سنکرون (مثل APIهای Django Ninja)
    """
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"chat_{conversation_id}",
        {"type": "chat_message_broadcast", "message_data": message_data},
    )


@transaction.atomic
def create_message_with_files_service(
    conversation_id: int, sender_user_id: int, uploaded_files, content: str | None
):
    """سرویس ثبت پیام متنی به همراه فایل(ها) در API"""

    # ۱. بررسی اینکه آیا کاربر عضو این مکالمه هست یا خیر
    is_participant = ConversationParticipant.objects.filter(
        conversation_id=conversation_id,
        user_id=sender_user_id,
    ).exists()
    if not is_participant:
        raise PermissionDenied()

    # ایجاد پیام در دیتابیس
    message = Message.objects.create(
        conversation_id=conversation_id,
        sender_user_id=sender_user_id,
        content=content,
    )

    file_instances = [
        MessageFiles(
            message_id=message.id,
            message_file=file,
            media_type=file.content_type,
            media_size=file.size,
        )
        for file in uploaded_files
    ]

    created_files = MessageFiles.objects.bulk_create(file_instances)

    payload = {
        "id": message.id,
        "conversation_id": message.conversation_id,
        "sender_user_id": message.sender_user_id,
        "content": message.content,
        "files": created_files,
        "created_at": message.created_at.isoformat()
        if hasattr(message, "created_at")
        else None,
    }

    # انتشار پیام جدید در وب‌سوکت جهت اطلاع همه‌جانبه اعضا
    broadcast_message_to_websocket(
        conversation_id=conversation_id, message_data=payload
    )

    return payload
