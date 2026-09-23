from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core_app.models import SoftDeleteMixin, ActiveMixin, ModifyMixin


class ChatTypeChoices(models.TextChoices):
    DIRECT = "DIRECT", _("دونفره")
    BUILDING_GROUP = "BUILDING_GROUP", _("گروه ساختمان")


class Conversation(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    chat_type = models.CharField(
        max_length=20, choices=ChatTypeChoices.choices, default=ChatTypeChoices.DIRECT
    )
    title = models.CharField(
        max_length=150, blank=True, null=True, help_text=_("عنوان مکالمه")
    )
    building_id = models.BigIntegerField(
        null=True, blank=True, db_index=True, help_text=_("ای دی ساختمان")
    )

    class Meta:
        db_table = "chat_conversation"


class ConversationParticipant(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    # TODO, set filter is_active in user chat message
    conversation = models.ForeignKey(
        Conversation, on_delete=models.DO_NOTHING, related_name="participants"
    )
    user_id = models.BigIntegerField(db_index=True)

    class Meta:
        db_table = "chat_participant"


class MessageFiles(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    message_file = models.FileField(upload_to="message_files/%Y/%m/%d")
    message = models.ForeignKey(
        "Message", on_delete=models.DO_NOTHING, related_name="message_files"
    )
    media_type = models.CharField(
        max_length=50, blank=True, null=True, help_text=_("نوع فایل")
    )
    media_size = models.PositiveIntegerField(help_text=_("حجم عکس"), blank=True)

    class Meta:
        db_table = "chat_message_files"

    def save(self, *args, **kwargs):
        self.media_size = self.message_file.size
        super().save(*args, **kwargs)


class Message(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    conversation = models.ForeignKey(
        Conversation, on_delete=models.DO_NOTHING, related_name="messages"
    )
    sender_user_id = models.BigIntegerField(db_index=True)
    content = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "chat_message"
        indexes = [
            models.Index(fields=["conversation", "-created_at"]),
        ]


class UserBlock(ModifyMixin, SoftDeleteMixin):
    blocker_user_id = models.BigIntegerField(
        db_index=True, help_text=_("آیدی کاربری که بلاک می‌کند")
    )
    blocked_user_id = models.BigIntegerField(
        db_index=True, help_text=_("آیدی کاربری که بلاک شده است")
    )

    class Meta:
        db_table = "chat_user_block"
        indexes = [
            models.Index(fields=["blocker_user_id", "blocked_user_id"]),
        ]
