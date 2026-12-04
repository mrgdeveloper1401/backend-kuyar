# api/v1/admin/ticket/filters.py
from django_filters.rest_framework import FilterSet

from apps.ticket_app.models import SupportTicket


class SupportTicketFilter(FilterSet):
    class Meta:
        model = SupportTicket
        fields = ("status", "category")
