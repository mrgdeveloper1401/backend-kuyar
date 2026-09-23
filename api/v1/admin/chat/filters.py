from django_filters.rest_framework import FilterSet

from apps.chat_app.models import Conversation


class ChatConversationFilter(FilterSet):
    class Meta:
        model = Conversation
        fields = ("chat_type", "building_id")
