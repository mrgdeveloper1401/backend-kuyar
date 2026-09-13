# api/v1/user/chat/schemas.py
from datetime import datetime
from typing import Optional, List

from ninja import Schema


class MessageFileOutSchema(Schema):
    id: int
    file_url: str
    media_type: Optional[str] = None
    media_size: Optional[int] = None


class MessageOutSchema(Schema):
    id: int
    conversation_id: int
    sender_user_id: int
    content: Optional[str] = None
    files: List[MessageFileOutSchema] = []
    created_at: Optional[datetime] = None
