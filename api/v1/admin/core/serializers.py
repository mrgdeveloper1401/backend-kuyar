from rest_framework.fields import ListField, CharField
from rest_framework.serializers import ModelSerializer, Serializer, IntegerField

from apps.core_app.models import Image, SiteMap, PublicNotification
from apps.notification_app.models import UserNotification


class ImageSerializer(ModelSerializer):
    class Meta:
        model = Image
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("upload_by_id", "converted_image")


class SiteMapSerializer(ModelSerializer):
    class Meta:
        model = SiteMap
        exclude = ("is_deleted", "deleted_at")


class DashboardCountSerializer(Serializer):
    user_count = IntegerField(read_only=True)
    payment_count = IntegerField(read_only=True)
    post_count = IntegerField(read_only=True)
    building_count = IntegerField(read_only=True)


class PublicNotificationSerializer(ModelSerializer):
    class Meta:
        model = PublicNotification
        exclude = ("is_deleted", "deleted_at")


class SendUserGroupNotificationSerializer(Serializer):
    user_ids = ListField(child=IntegerField())
    title = CharField()
    content = CharField()
    url_link = CharField(required=False)

    def create(self, validated_data):
        user_ids = validated_data.pop("user_ids")
        notifications = [
            UserNotification(user_id=user_id, **validated_data) for user_id in user_ids
        ]
        return UserNotification.objects.bulk_create(notifications, batch_size=300)
