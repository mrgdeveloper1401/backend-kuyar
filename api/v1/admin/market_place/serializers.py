from rest_framework.serializers import ModelSerializer

from apps.marketplace_app.models import LocalServiceCategory, LocalBusiness


class LocalCategorySerializer(ModelSerializer):
    class Meta:
        model = LocalServiceCategory
        exclude = ("is_deleted", "deleted_at")


class LocalBusinessSerializer(ModelSerializer):
    class Meta:
        model = LocalBusiness
        exclude = ("is_deleted", "deleted_at")
