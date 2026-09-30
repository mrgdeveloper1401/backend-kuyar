from ninja import Router, Status

from api.v1.user.auth.api import extract_user_id
from api.v1.user.wallet.schemas import UserWalletSchema
from api.v1.user.wallet.selectors import user_wallet_amount_selector

router = Router(tags=["v1_payment"])


@router.get("my_wallet", response={200: UserWalletSchema}, summary="کیف پول کاربر")
def my_wallet(request):
    user_id = extract_user_id(request)
    res = user_wallet_amount_selector(user_id=user_id)
    return Status(200, res)
