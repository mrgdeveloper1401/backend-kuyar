from rest_framework.serializers import ModelSerializer, Serializer, IntegerField

from apps.core_app.models import Image, SiteMap, PublicNotification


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
