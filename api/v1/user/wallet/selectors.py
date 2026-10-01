from django.shortcuts import get_object_or_404

from api.utils.exceptions import ObjectNotFound
from api.v1.user.wallet.schemas import PaymentTransactionFilterSchema
from apps.payment_app.models import WalletAccount, PaymentTransaction


def user_wallet_amount_selector(user_id: int):
    wallet, created = WalletAccount.objects.get_or_create(
        user_id=user_id, account_type="PLATFORM"
    )
    return wallet


def get_account_selector(user_id: int):
    try:
        return get_object_or_404(WalletAccount, user_id=user_id, is_active=True)
    except WalletAccount.DoesNotExist:
        raise ObjectNotFound(
            message="شما هنوز حسابی رو ندارید ابتدا باید حساب خود را بسازید"
        )


def payment_transaction_selector(user_id: int, filters: PaymentTransactionFilterSchema):
    """لیست تراکنش ها"""
    qs = PaymentTransaction.objects.filter.order_by("-id")
    return filters.filter(qs)
