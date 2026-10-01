from io import BytesIO
from uuid import uuid4

from django.core.files.storage import default_storage
from django.utils import timezone
from ninja import UploadedFile
from PIL import Image as PilImage

from api.utils.exceptions import ValidationError
from apps.core_app.models import Image


def upload_image_services(user_id: int, image: UploadedFile):
    if image.size > 2 * 1024 * 1024:
        raise ValidationError(message="Image is too big")

    try:
        format_ext = image.name.lower().split(".")[-1]
        if format_ext not in ["jpg", "jpeg", "png", "webp", "heic"]:
            raise ValidationError(
                message="فرمت فایل پشتیبانی نمی‌شود (فقط JPG, PNG, WebP, HEIC)."
            )
    except Exception:
        raise ValidationError(message="فرمت فایل نامعتبر است.")

    ext = format_ext
    unique_name = f"{uuid4()}.{ext}"
    date_path = timezone.now().strftime("%Y/%m/%d")
    upload_path = f"images/{date_path}/{unique_name}"

    file_obj = image.file

    if ext in ["jpg", "jpeg", "png", "webp"]:
        with BytesIO() as output:
            if ext == "webp":
                file_obj.seek(0)
                pil_img = PilImage.open(file_obj)
            else:
                pil_img = PilImage.open(file_obj).convert("RGB")

            pil_img.save(output, format="WEBP")
            output.seek(0)
            stored_file = default_storage.save(upload_path, output)
    else:
        stored_file = default_storage.save(upload_path, file_obj)

    img_instance = Image.objects.create(image=stored_file, upload_by_id=user_id)
    return img_instance
