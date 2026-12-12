# apps/auth_app/models.py
from typing import Iterable

from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.base import ModelBase
from django.utils.translation import gettext_lazy as _

from apps.auth_app.managers import UserManager
from apps.auth_app.validators import PhoneValidator
from apps.core_app.models import SoftDeleteMixin, ActiveMixin, ModifyMixin


class UserRoleChoices(models.TextChoices):
    resident = "Resident", _("ساکن/کاربر")
    manager = "manager", _("مدیر ساختمان")


class User(AbstractUser, ActiveMixin, ModifyMixin, SoftDeleteMixin):
    # TODO, use index gin in field (phone, first_name, last_name)
    phone = models.CharField(max_length=11, unique=True, validators=[PhoneValidator()])
    is_verified = models.BooleanField(
        default=False,
        help_text=_("این فیلد برای تایید  شماره موبایل هست هنگام ارسال د دریافت otp"),
    )
    email = models.EmailField(_("email address"), blank=True, unique=True)
    first_name = models.CharField(
        _("first name"), max_length=150, blank=True, null=True
    )
    last_name = models.CharField(_("last name"), max_length=150, blank=True, null=True)
    block_description = models.TextField(_("علت بلاکی"), blank=True, null=True)
    block_date = models.DateTimeField(_("block date"), blank=True, null=True)

    EMAIL_FIELD = "email"
    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["email", "username", "first_name", "last_name"]
    role = models.CharField(
        max_length=10,
        verbose_name=_("نقش های یوزر"),
        choices=UserRoleChoices.choices,
        default=UserRoleChoices.resident,
    )

    objects = UserManager()

    class Meta:
        db_table = "auth_user"


class UserAddress(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    # state = models.ForeignKey(
    #     State,
    #     on_delete=models.DO_NOTHING,
    #     related_name="user_address_states",
    # )
    # city = models.ForeignKey(
    #     City,
    #     on_delete=models.DO_NOTHING,
    #     related_name="user_address_cities",
    # )
    # user = models.ForeignKey(
    #     User, on_delete=models.DO_NOTHING, related_name="user_addresses"
    # )
    state_id = models.IntegerField(
        db_index=True, help_text=_("id state"), validators=[MinValueValidator(1)]
    )
    city_id = models.IntegerField(
        db_index=True, help_text=_("id city"), validators=[MinValueValidator(1)]
    )
    user_id = models.BigIntegerField(
        db_index=True, help_text=_("id user"), validators=[MinValueValidator(1)]
    )
    title = models.CharField(max_length=100, help_text=_("مثلاً خانه، محل کار، ..."))
    address_line = models.CharField(
        max_length=255, help_text=_("نشانی کامل (خیابان، پلاک، ...)")
    )
    postal_code = models.CharField(
        max_length=20,
    )
    latitude = models.DecimalField(
        max_digits=18,
        decimal_places=15,
        blank=True,
        null=True,
        help_text=_("عرض جغرافیایی"),
    )
    longitude = models.DecimalField(
        max_digits=18,
        decimal_places=15,
        blank=True,
        null=True,
        help_text=_("طول جغرافیایی"),
    )
    neighborhood_id = models.IntegerField(
        verbose_name=_("شناسه محله"),
        db_index=True,
        help_text=_("شناسه محله"),
        null=True,
    )

    class Meta:
        db_table = "auth_user_address"


class UserVerify(ModifyMixin, SoftDeleteMixin):
    """
    احراز هویت توسط سامانه شاهکار
    """

    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name="verify")
    nation_code = models.CharField(max_length=11, db_index=True)
    is_verify_phone_and_nation_code = models.BooleanField(
        default=False, db_default=False
    )

    class Meta:
        db_table = "user_verify"
