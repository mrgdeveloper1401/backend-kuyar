# api/v1/admin/ticket/serializers.py
from rest_framework.fields import BooleanField
from rest_framework.serializers import ModelSerializer

from apps.ticket_app.models import SupportTicket, SupportTicketMessage


class SupportTicketSerializer(ModelSerializer):
    class Meta:
        model = SupportTicket
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("requester_user_id", "is_active")

    def create(self, validated_data):
        user_id = self.context.get("request").user.id
        return SupportTicket.objects.create(requester_user_id=user_id, **validated_data)


class SupportTicketMessageSerializer(ModelSerializer):
    is_admin = BooleanField(read_only=True, source="")

    class Meta:
        model = SupportTicketMessage
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("ticket", "author_user_id", "is_active")

    def create(self, validated_data):
        ticket_id = self.context.get("ticket_id")
        author_user_id = self.context.get("request").user.id

        return SupportTicketMessage.objects.create(
            ticket_id=ticket_id, author_user_id=author_user_id, **validated_data
        )
