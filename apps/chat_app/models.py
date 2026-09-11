from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core_app.models import SoftDeleteMixin, ActiveMixin, ModifyMixin


class ChatTypeChoices(models.TextChoices):
    DIRECT = "DIRECT", _("دونفره")
    BUILDING_GROUP = "BUILDING_GROUP", _("گروه ساختمان")


class Conversation(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    chat_type = models.CharField(max_length=20, choices=ChatTypeChoices.choices)
    title = models.CharField(max_length=150, blank=True, null=True)
    building_id = models.BigIntegerField(null=True, blank=True, db_index=True)
    last_message_at = models.DateTimeField(auto_now=True, db_index=True)

    class Meta:
        db_table = "chat_conversation"


class ConversationParticipant(ModifyMixin):
    conversation = models.ForeignKey(
        Conversation, on_delete=models.DO_NOTHING, related_name="participants"
    )
    user_id = models.BigIntegerField(db_index=True)
    last_read_message_id = models.BigIntegerField(null=True, blank=True)
    is_muted = models.BooleanField(default=False)

    class Meta:
        db_table = "chat_participant"
        unique_together = ("conversation", "user_id")


class Message(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    conversation = models.ForeignKey(
        Conversation, on_delete=models.DO_NOTHING, related_name="messages"
    )
    sender_user_id = models.BigIntegerField(db_index=True)

    content = models.TextField(blank=True, null=True)
    media_url = models.CharField(max_length=500, blank=True, null=True)
    media_type = models.CharField(max_length=50, blank=True, null=True)

    # is_read = models.BooleanField(default=False)

    class Meta:
        db_table = "chat_message"
        indexes = [
            models.Index(fields=["conversation", "-created_at"]),
        ]
