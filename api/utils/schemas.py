from ninja import Schema


class MessageOut(Schema):
    success: bool
    message: str
