# # apps/core_app/models.py
from hashlib import sha1
from io import BytesIO
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from PIL import Image as PilImage

from apps.core_app.managers import SoftManager


class ActiveMixin(models.Model):
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True


class SoftDeleteMixin(models.Model):
    is_deleted = models.BooleanField(default=False, editable=False, db_default=False)
    deleted_at = models.DateTimeField(null=True, editable=False)

    objects = SoftManager()

    def delete(self, using=None, keep_parents=False):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    class Meta:
        abstract = True


class ModifyMixin(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class State(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    name = models.CharField(max_length=150)

    class Meta:
        db_table = "state"


class City(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    name = models.CharField(_("city name"), max_length=150)
    state = models.ForeignKey(State, on_delete=models.DO_NOTHING, related_name="cities")

    class Meta:
        db_table = "city"


class Image(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    image = models.ImageField(upload_to="images/%Y/%m/%d")
    converted_image = models.ImageField(
        blank=True,
        null=True,
        help_text=_("بعد از تبدیل به فرمت webp در این جا ذخیره میشود"),
    )
    image_size = models.IntegerField(blank=True, editable=False)
    image_width = models.IntegerField(blank=True, editable=False)
    image_height = models.IntegerField(blank=True, editable=False)
    image_hash = models.CharField(max_length=50, blank=True, editable=False)
    # upload_by = models.ForeignKey(
    #     "auth_app.User", on_delete=models.DO_NOTHING, related_name="user_images"
    # )
    upload_by_id = models.BigIntegerField(
        db_index=True, help_text=_("id from user"), validators=[MinValueValidator(1)]
    )

    @property
    def hash_image(self):
        hasher = sha1()
        for i in self.image.chunks():
            hasher.update(i)
        return hasher.hexdigest()

    def clean(self):
        if self.image.size > 1024 * 1024 * 1:
            raise ValidationError("حجم عکس نباید بیش تر از یک مگابایت باشد")

    def convert_into_webp(self):
        try:
            source = PilImage.open(self.image)
            source.load()
        except Exception as e:
            raise ValidationError("فایل تصویر معتبر نیست") from e

        if source.mode in ("RGBA", "LA", "P") and "transparency" in source.info:
            converted = source.convert("RGBA")
        else:
            converted = source.convert("RGB")

        output = BytesIO()

        converted.save(output, format="WEBP")

        original_name = Path(self.image.name).stem
        webp_name = f"{original_name}.webp"

        self.converted_image = ContentFile(output.getvalue(), name=webp_name)

    @property
    def get_image_format(self):
        if not self.image:
            return None

        try:
            img = PilImage.open(self.image)
            return img.format.lower() if img.format else None
        except Exception as e:
            raise ValidationError("خطا در چک کردن فورمت عکس") from e

    def save(self, *args, **kwargs):
        # check image format
        img_format = self.get_image_format
        if img_format != "webp":
            self.convert_into_webp()

        if self.pk:
            old = Image.objects.filter(pk=self.pk).only("image").first()
            if old and old.image.url != self.image.url:
                self.image_size = self.image.size
                self.image_width = self.image.width
                self.image_height = self.image.height
                self.image_hash = self.hash_image
            else:
                return super().save(*args, **kwargs)

        self.image_size = self.image.size
        self.image_width = self.image.width
        self.image_height = self.image.height
        self.image_hash = self.hash_image
        return super().save(*args, **kwargs)

    @property
    def have_web_format(self):
        return True if self.converted_image else False

    class Meta:
        db_table = "image"


class SiteMap(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    slug_text = models.TextField()
    changefreq = models.CharField(max_length=255)
    priority = models.CharField(max_length=255)
    last_modified = models.DateTimeField()

    class Meta:
        db_table = "site_map"


class PublicNotification(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    title = models.CharField(max_length=255)
    description = models.TextField()
    link = models.CharField(max_length=2048)
    building_id = models.IntegerField(
        _("Building ID"), db_index=True, blank=True, null=True
    )
    neighborhood_id = models.IntegerField(
        _("Neighborhood ID"), db_index=True, blank=True, null=True
    )

    class Meta:
        db_table = "public_notification"
