from apps.payment_app.models import UserWallet


def user_wallet_amount_selector(user_id: int):
    wallet, created = UserWallet.objects.get_or_create(user_id=user_id)
    return wallet
