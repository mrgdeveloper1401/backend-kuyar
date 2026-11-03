from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _


class PhoneValidator(RegexValidator):
    regex = r"^\d{11}$"
    message = _("شماره تلفن باید یازده رقمی باشد")
