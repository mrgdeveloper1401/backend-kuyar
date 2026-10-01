from typing import List

from ninja import Router, Status, Query
from ninja.pagination import paginate, PageNumberPagination

from api.v1.user.auth.api import extract_user_id
from api.v1.user.wallet.schemas import (
    UserWalletSchema,
    PaymentTransactionSchema,
    PaymentTransactionCreateSchema,
    PaymentTransactionFilterSchema,
)
from api.v1.user.wallet.selectors import (
    user_wallet_amount_selector,
    payment_transaction_selector,
)
from api.v1.user.wallet.services import payment_transaction_services

router = Router(tags=["v1_payment"])


@router.get("my_wallet", response={200: UserWalletSchema}, summary="کیف پول کاربر")
def my_wallet(request):
    user_id = extract_user_id(request)
    res = user_wallet_amount_selector(user_id=user_id)
    return Status(200, res)


@router.get(
    "/payment_transaction",
    response={200: List[PaymentTransactionSchema]},
    summary="تراکنش ها",
)
@paginate(PageNumberPagination, page_size=20)
def payment_transaction(request, filters: PaymentTransactionFilterSchema = Query(...)):
    user_id = extract_user_id(request)
    res = payment_transaction_selector(user_id=user_id, filters=filters)
    return Status(200, res)


@router.post(
    "/payment_transaction",
    response={201: PaymentTransactionSchema},
    summary="ایجاد تراکنش",
)
def create_payment_transaction(request, data: PaymentTransactionCreateSchema):
    """method --> (GATEWAY, WALLET, CASH, BANK_TRANSFER) \n
    transaction_type --> (WALLET_TOPUP, WALLET_PAYOUT) \n
    status --> default is INITIATED
    """
    user_id = extract_user_id(request)
    res = payment_transaction_services(user_id=user_id, data=data)
    return Status(201, res)
