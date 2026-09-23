from rest_framework.serializers import ModelSerializer

from apps.core_app.models import Image


class ImageSerializer(ModelSerializer):
    class Meta:
        model = Image
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("upload_by_id", "converted_image")
