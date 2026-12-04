# apps/chat_app/routing.py
from django.urls import path

from apps.chat_app.consumers import ChatConsumer


websocket_urlpatterns = [
    path(r"ws/chat/(?P<conversation_id>\d+/)/$", ChatConsumer.as_asgi()),
]
