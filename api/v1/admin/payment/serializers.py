from rest_framework.exceptions import NotFound
from rest_framework.serializers import ModelSerializer

from apps.payment_app.models import WalletAccount, PaymentTransaction


class UserWalletSerializer(ModelSerializer):
    class Meta:
        model = WalletAccount
        exclude = ("is_deleted", "deleted_at")


class UpdateUserWalletSerializer(ModelSerializer):
    class Meta:
        model = WalletAccount
        fields = ("balance",)


class PaymentTransactionSerializer(ModelSerializer):
    class Meta:
        model = PaymentTransaction
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("account",)

    def create(self, validated_data):
        wallet_id = self.context.get("wallet_pk")

        if not PaymentTransaction.objects.get(account_id=wallet_id).exists():
            raise NotFound("Payment transaction does not exist")

        return PaymentTransaction.objects.create(account_id=wallet_id, **validated_data)


class ReportPaymentTransactionSerializer(ModelSerializer):
    class Meta:
        model = PaymentTransaction
        exclude = ("is_deleted", "deleted_at")
