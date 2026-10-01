from typing import Optional

from ninja import ModelSchema, FilterSchema, Field

from apps.payment_app.models import WalletAccount, PaymentTransaction


class UserWalletSchema(ModelSchema):
    class Meta:
        model = WalletAccount
        fields = ("user_id", "balance", "account_type")


class PaymentTransactionSchema(ModelSchema):
    class Meta:
        model = PaymentTransaction
        exclude = ("is_deleted", "deleted_at")


class PaymentTransactionCreateSchema(ModelSchema):
    class Meta:
        model = PaymentTransaction
        fields = ("amount", "method", "transaction_type")


class PaymentTransactionFilterSchema(FilterSchema):
    reference_id: Optional[str] = Field(None, q="reference_id")
    transaction_type: Optional[str] = Field(None, q="transaction_type")
    status: Optional[str] = Field(None, q="status")
    method: Optional[str] = Field(None, q="method")
