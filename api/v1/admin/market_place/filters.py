from django_filters.rest_framework import FilterSet

from apps.marketplace_app.models import (
    LocalBusiness,
    ServiceRequest,
    ScheduleProposal,
    ServiceReview,
)


class LocalBusinessFilter(FilterSet):
    class Meta:
        model = LocalBusiness
        fields = ("category", "status")


class RequestFilter(FilterSet):
    class Meta:
        model = ServiceRequest
        fields = ("status",)


class ScheduleProposalFilter(FilterSet):
    class Meta:
        model = ScheduleProposal
        fields = ("kind", "status")


class RequestReviewFilter(FilterSet):
    class Meta:
        model = ServiceReview
        fields = ("rating",)
