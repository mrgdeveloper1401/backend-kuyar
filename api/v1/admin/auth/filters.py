from django.db.models import Q
from django_filters.rest_framework import FilterSet, CharFilter

from apps.auth_app.models import User
from apps.notification_app.models import UserNotification


class UserFilter(FilterSet):
    phone = CharFilter(field_name="phone", lookup_expr="startswith")
    first_name = CharFilter(field_name="first_name", lookup_expr="startswith")
    last_name = CharFilter(field_name="last_name", lookup_expr="startswith")
    search = CharFilter(method="filter_search")

    class Meta:
        model = User
        fields = ("phone", "first_name", "last_name", "search")

    def filter_search(self, queryset, name, value):
        values = value.strip()
        if not values:
            return queryset

        if values.isdigit():
            return queryset.filter(phone__startswith=int(values))

        return queryset.filter(
            Q(first_name__startswith=value) | Q(last_name__startswith=value)
        )


class NotificationFilter(FilterSet):
    class Meta:
        model = UserNotification
        fields = ("user_id",)


class UserPhoneFilter(FilterSet):
    phone = CharFilter(field_name="phone", lookup_expr="startswith")

    class Meta:
        model = User
        fields = ("phone",)
