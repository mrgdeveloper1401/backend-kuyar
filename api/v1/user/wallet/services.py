from api.v1.user.wallet.schemas import PaymentTransactionCreateSchema
from api.v1.user.wallet.selectors import get_account_selector
from apps.payment_app.models import PaymentTransaction


def payment_transaction_services(user_id: int, data: PaymentTransactionCreateSchema):
    """ایجاد تراکنش"""
    payload = data.model_dump()

    # TODO, use gateway

    get_account = get_account_selector(user_id=user_id)

    return PaymentTransaction.objects.create(
        payer_user=user_id, account=get_account, **payload
    )
