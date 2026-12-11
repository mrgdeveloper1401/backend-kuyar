# apps/chat_app/services.py
from channels.db import database_sync_to_async
from django.db import transaction

from apps.auth_app.models import User
from apps.chat_app.models import (
    ConversationParticipant,
    Message,
    UploadFile,
    MessageFiles,
)


@database_sync_to_async
def is_user_participant(conversation_id: int, user_id: int) -> bool:
    """بررسی اینکه آیا این کاربر عضو این گفتگو است یا نه"""
    return ConversationParticipant.objects.filter(
        conversation_id=conversation_id, user_id=user_id
    ).exists()


@database_sync_to_async
def is_staff_user(user_id: int) -> bool:
    return User.objects.filter(id=user_id, is_staff=True).exists()


@database_sync_to_async
def create_chat_message(
    conversation_id: int,
    sender_user_id: int,
    content: str = "",
    message_file_ids: list[int] | None = None,
):
    with transaction.atomic():
        message = Message.objects.create(
            conversation_id=conversation_id,
            sender_user_id=sender_user_id,
            content=content or "",
        )

        # اتصال فایل‌ها (اگر آپلود شده باشند)
        files_data = []
        if message_file_ids:
            upload_files = UploadFile.objects.filter(
                id__in=message_file_ids, is_active=True
            )
            for uf in upload_files:
                MessageFiles.objects.create(
                    message_id=message.id,
                    message_file_id=uf.id,
                )
                files_data.append(
                    {
                        "id": uf.id,
                        "message_file": {
                            "id": uf.id,
                            "message_file": uf.message_file.url
                            if uf.message_file
                            else None,
                            "media_type": uf.media_type,
                            "media_size": uf.media_size,
                        },
                        "media_type": uf.media_type,
                        "media_size": uf.media_size,
                    }
                )

        return {
            "id": message.id,
            "conversation": int(conversation_id),
            "sender_user_id": message.sender_user_id,
            "content": message.content,
            "is_active": message.is_active,
            "created_at": message.created_at.isoformat(),
            "updated_at": message.updated_at.isoformat(),
            "message_files": files_data,
        }
