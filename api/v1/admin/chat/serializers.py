from rest_framework.serializers import ModelSerializer

from apps.chat_app.models import Message, Conversation, MessageFiles


class AdminConversationSerializer(ModelSerializer):
    class Meta:
        model = Conversation
        exclude = ("is_deleted", "deleted_at")


class UpdateConversationSerializer(ModelSerializer):
    class Meta:
        model = Conversation
        fields = ("is_active",)


class ConversationPrincipalSerializer(ModelSerializer):
    class Meta:
        model = Conversation
        exclude = ("is_deleted", "deleted_at")


class AdminMessageFileSerializer(ModelSerializer):
    class Meta:
        model = MessageFiles
        exclude = ("is_deleted", "deleted_at")


class AdminMessageSerializer(ModelSerializer):
    message_files = AdminMessageFileSerializer(many=True)

    class Meta:
        model = Message
        exclude = ("is_deleted", "deleted_at")


class AdminUpdateMessageSerializer(ModelSerializer):
    class Meta:
        model = Message
        fields = ("is_active",)
