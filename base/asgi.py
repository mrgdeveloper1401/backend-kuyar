"""
ASGI config for base project.
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "base.settings")

django_asgi_application = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter
from apps.chat_app.routing import websocket_urlpatterns
from base.utils.jwt_auth import JwtAuthMiddleware

application = ProtocolTypeRouter(
    {
        "http": django_asgi_application,
        "websocket": JwtAuthMiddleware(
            URLRouter(websocket_urlpatterns)
        ),
    }
)
