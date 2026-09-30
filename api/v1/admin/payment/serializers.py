from rest_framework.serializers import ModelSerializer

from apps.payment_app.models import UserWallet


class UserWalletSerializer(ModelSerializer):
    class Meta:
        model = UserWallet
        exclude = ("is_deleted", "deleted_at")


class UpdateUserWalletSerializer(ModelSerializer):
    class Meta:
        model = UserWallet
        fields = ("amount",)
