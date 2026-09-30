from ninja import ModelSchema

from apps.payment_app.models import UserWallet


class UserWalletSchema(ModelSchema):
    class Meta:
        model = UserWallet
        fields = ("user_id", "amount")
