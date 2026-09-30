from django_filters.rest_framework import FilterSet

from apps.marketplace_app.models import LocalBusiness


class LocalBusinessFilter(FilterSet):
    class Meta:
        model = LocalBusiness
        fields = ("category", "status")
