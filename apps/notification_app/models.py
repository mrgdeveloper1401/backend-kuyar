from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core_app.models import ActiveMixin, ModifyMixin, SoftDeleteMixin


class UserNotification(ActiveMixin, ModifyMixin, SoftDeleteMixin):
    # user = models.ForeignKey(
    #     User, on_delete=models.DO_NOTHING, related_name="notifications"
    # )
    user_id = models.BigIntegerField(
        db_index=True, help_text=_("id of user"), validators=[MinValueValidator(1)]
    )
    title = models.CharField(max_length=256)
    content = models.TextField()
    url_link = models.CharField(max_length=512, blank=True, null=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        db_table = "auth_user_notification"
