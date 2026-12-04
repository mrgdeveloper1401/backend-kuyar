# api/v1/admin/ticket/views.py
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet

from api.utils.paginations import CustomPagination
from api.v1.admin.ticket.filters import SupportTicketFilter
from api.v1.admin.ticket.serializers import (
    SupportTicketSerializer,
    SupportTicketMessageSerializer,
)
from apps.ticket_app.models import SupportTicket, SupportTicketMessage


@extend_schema(tags=["v1_admin_building"])
class SupportTicketViewSet(ModelViewSet):
    permission_classes = (IsAdminUser,)
    pagination_class = CustomPagination
    queryset = SupportTicket.objects.order_by("-id").filter(is_active=True)
    filterset_class = SupportTicketFilter
    serializer_class = SupportTicketSerializer


@extend_schema(tags=["v1_admin_building"])
class SupportTicketMessageViewSet(ModelViewSet):
    permission_classes = (IsAdminUser,)
    serializer_class = SupportTicketMessageSerializer
    pagination_class = CustomPagination

    def get_queryset(self):
        ticket_id = self.kwargs.get("support_ticket_pk")
        return SupportTicketMessage.objects.filter(ticket_id=ticket_id, is_active=True)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["ticket_id"] = self.kwargs.get("support_ticket_pk")
        return context

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active", "updated_at"])
