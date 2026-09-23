from django_filters.rest_framework import FilterSet

from apps.auth_app.models import User


class UserFilter(FilterSet):
    class Meta:
        model = User
        fields = ("phone", 'username', 'email')
