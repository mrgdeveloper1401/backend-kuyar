from rest_framework.exceptions import NotFound
from rest_framework.serializers import ModelSerializer

from apps.building_app.models import Building
from apps.chat_app.models import Message, Conversation, MessageFiles, UploadFile


class AdminConversationSerializer(ModelSerializer):
    class Meta:
        model = Conversation
        exclude = ("is_deleted", "deleted_at")

    def create(self, validated_data):
        building_id = validated_data.pop("building_id")
        # TODO, use in microservices
        if not Building.objects.filter(pk=building_id).exists():
            raise NotFound("Building with id {} does not exist".format(building_id))
        return Conversation.objects.create(**validated_data, building_id=building_id)


class UpdateConversationSerializer(ModelSerializer):
    class Meta:
        model = Conversation
        fields = ("is_active", "title")


class ConversationPrincipalSerializer(ModelSerializer):
    class Meta:
        model = Conversation
        exclude = ("is_deleted", "deleted_at")


class AdminMessageFileSerializer(ModelSerializer):
    class Meta:
        model = MessageFiles
        exclude = ("is_deleted", "deleted_at")


class AdminMessageSerializer(ModelSerializer):
    message_files = AdminMessageFileSerializer(
        many=True, allow_null=True, required=False
    )

    class Meta:
        model = Message
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("conversation", "sender_user_id", "is_active")

    def create(self, validated_data):
        sender_user_id = self.context.get("request").user.id
        conversation_id = self.context.get("conversation_id")
        return Message.objects.create(
            sender_user_id=sender_user_id,
            conversation_id=conversation_id,
            **validated_data,
        )


class AdminUpdateMessageSerializer(ModelSerializer):
    class Meta:
        model = Message
        fields = ("is_active",)


class UploadFileSerializer(ModelSerializer):
    class Meta:
        model = UploadFile
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("media_type", "media_size", "is_active")

    def create(self, validated_data):
        user_id = self.context["request"].user.id
        return UploadFile.objects.create(upload_by_id=user_id, **validated_data)
