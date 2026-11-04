from django_filters.rest_framework import FilterSet, CharFilter

from apps.auth_app.models import User
from apps.notification_app.models import UserNotification


class UserFilter(FilterSet):
    phone = CharFilter(field_name="phone", lookup_expr="startswith")
    first_name = CharFilter(field_name="first_name", lookup_expr="startswith")

    class Meta:
        model = User
        fields = ("phone", "username", "email", "first_name")


class NotificationFilter(FilterSet):
    class Meta:
        model = UserNotification
        fields = ("user_id",)


class UserPhoneFilter(FilterSet):
    phone = CharFilter(field_name="phone", lookup_expr="startswith")

    class Meta:
        model = User
        fields = ("phone",)
