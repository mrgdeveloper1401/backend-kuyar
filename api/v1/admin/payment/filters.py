from django_filters.rest_framework import FilterSet

from apps.payment_app.models import WalletAccount, PaymentTransaction


class UserWalletFilter(FilterSet):
    class Meta:
        model = WalletAccount
        fields = ("account_type",)


class PaymentTransactionFilter(FilterSet):
    class Meta:
        model = PaymentTransaction
        fields = ("status", "transaction_type", "direction")


class ReportPaymentTransactionFilter(FilterSet):
    class Meta:
        model = PaymentTransaction
        fields = ("status", "transaction_type", "direction", "reference_id")
