from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from apps.chat_app.models import (
    ConversationParticipant,
    Message,
)


class ChatConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        self.conversation_id = self.scope["url_route"]["kwargs"]["conversation_id"]
        self.group_name = f"chat_{self.conversation_id}"

        if not self.user.is_authenticated:
            await self.close(code=4401)
            return

        is_participant = await self.is_conversation_participant(
            user_id=self.user.id,
            conversation_id=self.conversation_id,
        )

        if not is_participant:
            await self.close(code=4403)
            return

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name,
        )

        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name,
            )

    async def receive_json(self, content, **kwargs):
        event_type = content.get("type")

        if event_type != "message.send":
            await self.send_json(
                {
                    "type": "error",
                    "code": "unsupported_event",
                    "message": "نوع رویداد پشتیبانی نمی‌شود.",
                }
            )
            return

        message_content = content.get("content")

        if not isinstance(message_content, str):
            await self.send_json(
                {
                    "type": "error",
                    "code": "invalid_content",
                    "message": "متن پیام معتبر نیست.",
                }
            )
            return

        message_content = message_content.strip()

        if not message_content:
            await self.send_json(
                {
                    "type": "error",
                    "code": "empty_message",
                    "message": "متن پیام نمی‌تواند خالی باشد.",
                }
            )
            return

        message = await self.create_message(
            conversation_id=self.conversation_id,
            sender_user_id=self.user.id,
            content=message_content,
        )

        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat.message",
                "message": message,
            },
        )

    async def chat_message(self, event):
        await self.send_json(
            {
                "type": "message.created",
                "message": event["message"],
            }
        )

    @database_sync_to_async
    def is_conversation_participant(
        self,
        *,
        user_id: int,
        conversation_id: int,
    ) -> bool:
        return ConversationParticipant.objects.filter(
            conversation_id=conversation_id,
            user_id=user_id,
        ).exists()

    @database_sync_to_async
    def create_message(
        self,
        *,
        conversation_id: int,
        sender_user_id: int,
        content: str,
    ) -> dict:
        message = Message.objects.create(
            conversation_id=conversation_id,
            sender_user_id=sender_user_id,
            content=content,
        )

        return {
            "id": message.id,
            "conversation_id": message.conversation_id,
            "sender_user_id": message.sender_user_id,
            "content": message.content,
            "media_url": message.media_url,
            "media_type": message.media_type,
            "created_at": message.created_at.isoformat(),
        }
