from rest_framework.serializers import ModelSerializer

from apps.marketplace_app.models import (
    LocalServiceCategory,
    LocalBusiness,
    ServiceConversation,
    ServiceMessage,
    ServiceRequest,
    ScheduleProposal,
    ServiceReview,
    NeighborhoodNeighbor,
    BusinessReferral,
)


class LocalCategorySerializer(ModelSerializer):
    class Meta:
        model = LocalServiceCategory
        exclude = ("is_deleted", "deleted_at")


class LocalBusinessSerializer(ModelSerializer):
    class Meta:
        model = LocalBusiness
        exclude = ("is_deleted", "deleted_at")


class LocalConversationSerializer(ModelSerializer):
    class Meta:
        model = ServiceConversation
        exclude = ("is_deleted", "deleted_at")


class ServiceMessageSerializer(ModelSerializer):
    class Meta:
        model = ServiceMessage
        exclude = ("is_deleted", "deleted_at")


class ServiceRequestSerializer(ModelSerializer):
    class Meta:
        model = ServiceRequest
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("business",)

    def create(self, validated_data):
        business_id = self.context.get("business_pk")
        return ServiceRequest.objects.create(business_id=business_id, **validated_data)


class ScheduleProposalSerializer(ModelSerializer):
    class Meta:
        model = ScheduleProposal
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("request",)

    def create(self, validated_data):
        request_id = self.context.get("request_id")
        return ScheduleProposal.objects.create(request_id=request_id, **validated_data)


class ServiceReviewSerializer(ModelSerializer):
    class Meta:
        model = ServiceReview
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("request",)

    def create(self, validated_data):
        request_id = self.context.get("request_id")
        return ServiceReview.objects.create(request_id=request_id, **validated_data)


class NeighborhoodNeighborSerializer(ModelSerializer):
    class Meta:
        model = NeighborhoodNeighbor
        exclude = ("is_deleted", "deleted_at")


class BusinessReferralSerializer(ModelSerializer):
    class Meta:
        model = BusinessReferral
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("business",)

    def create(self, validated_data):
        business_id = self.context.get("business_pk")
        return BusinessReferral.objects.create(
            business_id=business_id, **validated_data
        )
