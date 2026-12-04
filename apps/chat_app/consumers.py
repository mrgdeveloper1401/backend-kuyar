# apps/chat_app/consumer.py
import orjson
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from apps.chat_app.services import (
    is_user_participant,
    create_chat_message,
    # can_send_message_in_conversation,
)


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope["url_route"]["kwargs"]["conversation_id"]
        self.room_group_name = f"chat_{self.conversation_id}"
        self.user_id = self.scope.get("user_id")

        if not self.user_id:
            await self.close(code=4001)  # Unauthorized
            return

        has_access = await is_user_participant(self.conversation_id, self.user_id)
        if not has_access:
            await self.close(code=4003)  # Forbidden
            return

        #  # ۳. اضافه کردن کاربر به گروه Redis برای این مکالم
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)

        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(
                self.room_group_name, self.channel_name
            )

    async def receive(self, text_data):
        """دریافت پیام ارسالی از کلاینت"""
        try:
            data = orjson.loads(text_data)
            content = data.get("content", "").strip()

            if not content:
                return

            # بررسی وضعیت بلاک قبل از ذخیره پیام
            # can_send_message = await database_sync_to_async(
            #     can_send_message_in_conversation
            # )(self.conversation_id, self.user_id)
            # if not can_send_message:
            #     await self.send(
            #         text_data=orjson.dumps(
            #             {"error": "امکان ارسال پیام به این کاربر وجود ندارد"}
            #         )
            #     )
            #     return

            # ارسال پیام
            saved_message = await create_chat_message(
                conversation_id=self.conversation_id,
                sender_user_id=self.user_id,
                content=content,
            )

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_message_broadcast",
                    "message_data": saved_message,
                },
            )
        except Exception as e:
            await self.send(text_data=orjson.dumps({"error": str(e)}))

    async def chat_message_broadcast(self, event):
        """این متد زمانی صدا زده می‌شود که پیامی از لایه ردیس دریافت شود"""
        message_data = event["message_data"]
        await self.send(
            text_data=orjson.dumps(
                {
                    "type": "new_message",
                    "data": message_data,
                }
            )
        )
