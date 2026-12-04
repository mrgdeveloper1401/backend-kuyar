# apps/chat_app/routing.py
from django.urls import path

from apps.chat_app.consumers import ChatConsumer


websocket_urlpatterns = [
    path(r"ws/chat/<conversation_id>/", ChatConsumer.as_asgi()),
]
