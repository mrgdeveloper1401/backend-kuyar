# api/v1/user/notification/schemas.py

from ninja import Schema


class UserNotificationSchema(Schema):
    id: int
    title: str
    content: str
    url_link: str
    is_read: bool


class UnreadNotificationCountSchema(Schema):
    count: int


class NotificationMessageSchema(Schema):
    message: str
