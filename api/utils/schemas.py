from ninja import Schema


class MessageOut(Schema):
    """use django-ninja"""

    success: bool
    message: str
