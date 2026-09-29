from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core_app.models import ModifyMixin, SoftDeleteMixin, ActiveMixin


class BusinessStatus(models.TextChoices):
    PENDING = "PENDING", _("در انتظار تأیید")
    ACTIVE = "ACTIVE", _("فعال")
    SUSPENDED = "SUSPENDED", _("معلق")


class RequestStatus(models.TextChoices):
    SUBMITTED = "SUBMITTED", _("ثبت‌شده")
    ACCEPTED = "ACCEPTED", _("پذیرفته‌شده")
    REJECTED = "REJECTED", _("ردشده")
    SCHEDULED = "SCHEDULED", _("زمان‌بندی‌شده")
    CHANGE_PENDING = "CHANGE_PENDING", _("در انتظار تأیید تغییر")
    AWAITING_COMPLETION = "AWAITING_COMPLETION", _("در انتظار تأیید تکمیل")
    COMPLETED = "COMPLETED", _("تکمیل‌شده")
    CANCELLED = "CANCELLED", _("لغوشده")


class LocalServiceCategory(ActiveMixin, ModifyMixin, SoftDeleteMixin):
    title = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, allow_unicode=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.DO_NOTHING,
        null=True,
        blank=True,
        related_name="children",
    )

    class Meta:
        db_table = "local_service_category"


class LocalBusiness(ActiveMixin, ModifyMixin, SoftDeleteMixin):
    owner_user_id = models.BigIntegerField(db_index=True)
    category = models.ForeignKey(
        LocalServiceCategory, on_delete=models.DO_NOTHING, related_name="businesses"
    )
    neighborhood_id = models.IntegerField(db_index=True)

    title = models.CharField(max_length=200, db_index=True)
    description = models.TextField()
    poster = models.JSONField(default=dict, blank=True)  # پوستر اصلی
    cover_images = models.JSONField(default=list, blank=True)

    status = models.CharField(
        max_length=20, choices=BusinessStatus.choices, default=BusinessStatus.PENDING
    )
    rating_avg = models.FloatField(default=0)
    rating_count = models.PositiveIntegerField(default=0)
    is_top_neighborhood = models.BooleanField(default=False)
    discoverable_in_neighbors = models.BooleanField(default=False)

    class Meta:
        db_table = "local_business"


class BusinessPortfolioItem(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    business = models.ForeignKey(
        LocalBusiness, on_delete=models.DO_NOTHING, related_name="portfolio"
    )
    title = models.CharField(max_length=200)
    image = models.JSONField(default=dict, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "local_business_portfolio"


class ServiceConversation(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    """چت جدا از اپ گفتگوی عمومی؛ تاریخچهٔ قیمت اینجاست."""

    business = models.ForeignKey(
        LocalBusiness, on_delete=models.DO_NOTHING, related_name="conversations"
    )
    resident_user_id = models.BigIntegerField(db_index=True)

    class Meta:
        db_table = "local_service_conversation"


class ServiceMessage(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    conversation = models.ForeignKey(
        ServiceConversation, on_delete=models.DO_NOTHING, related_name="messages"
    )
    author_user_id = models.BigIntegerField(db_index=True)
    body = models.TextField(blank=True)
    quoted_price = models.FloatField(null=True, blank=True)

    class Meta:
        db_table = "local_service_message"


class ServiceRequest(ActiveMixin, ModifyMixin, SoftDeleteMixin):
    business = models.ForeignKey(
        LocalBusiness, on_delete=models.DO_NOTHING, related_name="requests"
    )
    requester_user_id = models.BigIntegerField(db_index=True)
    neighborhood_id = models.IntegerField(db_index=True)
    # conversation = models.ForeignKey(
    #     ServiceConversation, on_delete=models.DO_NOTHING, null=True, blank=True
    # )

    description = models.TextField()
    status = models.CharField(
        max_length=24,
        choices=RequestStatus.choices,
        default=RequestStatus.SUBMITTED,
        db_index=True,
    )
    agreed_price = models.FloatField(null=True, blank=True)
    scheduled_start = models.DateTimeField(null=True, blank=True)
    scheduled_end = models.DateTimeField(null=True, blank=True)
    requester_completed_at = models.DateTimeField(null=True, blank=True)
    business_completed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    rejected_reason = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "local_service_request"


class ScheduleProposal(ActiveMixin, ModifyMixin, SoftDeleteMixin):
    """هم تعیین زمان اولیه، هم درخواست تغییر بعدی. تا تأیید طرف مقابل اعمال نمی‌شود."""

    class Kind(models.TextChoices):
        INITIAL = "INITIAL", _("زمان اولیه")
        CHANGE = "CHANGE", _("درخواست تغییر")

    class ProposalStatus(models.TextChoices):
        PENDING = "PENDING", _("در انتظار")
        ACCEPTED = "ACCEPTED", _("تأییدشده")
        REJECTED = "REJECTED", _("ردشده")

    request = models.ForeignKey(
        ServiceRequest, on_delete=models.DO_NOTHING, related_name="proposals"
    )
    proposed_by_user_id = models.BigIntegerField(db_index=True)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    detail = models.TextField(blank=True)
    status = models.CharField(
        max_length=16, choices=ProposalStatus.choices, default=ProposalStatus.PENDING
    )

    class Meta:
        db_table = "local_service_schedule_proposal"


class ServiceReview(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    class Target(models.TextChoices):
        BUSINESS = "BUSINESS", _("به کسب‌وکار")
        RESIDENT = "RESIDENT", _("به ساکن")

    request = models.ForeignKey(
        ServiceRequest, on_delete=models.DO_NOTHING, related_name="reviews"
    )
    reviewer_user_id = models.BigIntegerField(db_index=True)
    target = models.CharField(max_length=16, choices=Target.choices)
    rating = models.PositiveSmallIntegerField()  # ۱ تا ۵
    comment = models.TextField(blank=True)

    class Meta:
        db_table = "local_service_review"


class NeighborhoodNeighbor(ActiveMixin, ModifyMixin, SoftDeleteMixin):
    """محله به محله"""

    neighborhood_id = models.IntegerField(db_index=True)
    neighbor_neighborhood_id = models.IntegerField(db_index=True)

    class Meta:
        db_table = "neighborhood_neighbor"


class BusinessReferral(ActiveMixin, ModifyMixin, SoftDeleteMixin):
    business = models.ForeignKey(
        LocalBusiness, on_delete=models.DO_NOTHING, related_name="referrals"
    )
    referrer_user_id = models.BigIntegerField(db_index=True)
    referred_user_id = models.BigIntegerField(db_index=True)
    points_awarded = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "local_business_referral"
