# apps/chat_app/middleware.py
from urllib.parse import parse_qs

import jwt
from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware

from base import settings


@database_sync_to_async
def get_user_id_from_token(token_string: str):
    try:
        payload = jwt.decode(token_string, settings.SECRET_KEY, algorithms=["HS256"])
        return payload.get("user_id")
    except Exception:
        return None


class JwtAuthMiddleware(BaseMiddleware):
    async def __call__(self, scope, receive, send):
        query_string = scope.get("query_string", b"").decode("utf-8")
        query_params = parse_qs(query_string)
        token = query_params.get("token", None)[0]

        scope["user_id"] = None
        if token:
            scope["user_id"] = await get_user_id_from_token(token)

        return await super().__call__(scope, receive, send)
