# api/v1/user/chat/api.py
from typing import List, Optional

from ninja import Router, UploadedFile, Form, Status
from ninja.pagination import paginate, PageNumberPagination

from api.v1.user.auth.api import _extract_user_id
from api.v1.user.chat.schemas import MessageOutSchema
from api.v1.user.chat.selectors import get_conversation_messages_for_user
from api.v1.user.chat.services import create_message_with_files_service


chat_router = Router(tags=["chat"])


@chat_router.get(
    "/conversations/{conversation_id}/messages",
    response=List[MessageOutSchema],
    summary="دریافت تاریخچه پیام‌های یک گفت‌وگو",
)
@paginate(PageNumberPagination(page_size=30))
def list_conversation_message(request, conversation_id: int):
    user_id = _extract_user_id(request=request)
    messages = get_conversation_messages_for_user(
        conversation_id=conversation_id, current_user_id=user_id
    )
    return messages


@chat_router.post(
    "/conversations/{conversation_id}/messages/files",
    response={201: MessageOutSchema},
    summary="Conversation Messages with files",
)
def send_message_with_files(
    request,
    conversation_id: int,
    files: List[UploadedFile],
    content: Optional[str] = Form(None),
):
    """
    آپلود فایل‌های پیام چت:
    - فایل‌ها از طریق multipart/form-data ارسال می‌شوند.
    - پیام ذخیره شده و بلادرنگ به لایه وب‌سوکت ارسال می‌شود.
    """
    user_id = _extract_user_id(request=request)
    result = create_message_with_files_service(
        conversation_id=conversation_id,
        sender_user_id=user_id,
        uploaded_files=files,
        content=content,
    )
    return Status(201, result)
