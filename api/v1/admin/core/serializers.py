from rest_framework.serializers import ModelSerializer

from apps.core_app.models import Image, SiteMap


class ImageSerializer(ModelSerializer):
    class Meta:
        model = Image
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("upload_by_id", "converted_image")


class SiteMapSerializer(ModelSerializer):
    class Meta:
        model = SiteMap
        exclude = ("is_deleted", "deleted_at")
