from django_filters.rest_framework import FilterSet

from apps.auth_app.models import User
from apps.notification_app.models import UserNotification


class UserFilter(FilterSet):
    class Meta:
        model = User
        fields = ("phone", "username", "email")


class NotificationFilter(FilterSet):
    class Meta:
        model = UserNotification
        fields = ("user_id",)


class UserPhoneFilter(FilterSet):
    class Meta:
        model = User
        fields = ("phone",)
