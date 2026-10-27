from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.core_app.models import SoftDeleteMixin, ActiveMixin, ModifyMixin


class FeedScopeChoices(models.TextChoices):
    BUILDING = "BUILDING", _("فقط اعضای ساختمان")
    NEIGHBORHOOD = "NEIGHBORHOOD", _("اهالی محله")


class ReactionChoices(models.TextChoices):
    LIKE = "LIKE", _("لایک")
    CLAP = "CLAP", _("تشویق")
    WARN = "WARN", _("هشدار/مهم")


class Post(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    author_user_id = models.BigIntegerField(db_index=True)
    scope = models.CharField(
        max_length=20,
        choices=FeedScopeChoices.choices,
        default=FeedScopeChoices.BUILDING,
    )

    # فیلترهای جغرافیایی و ساختمانی
    building_id = models.BigIntegerField(null=True, blank=True, db_index=True)
    neighborhood_id = models.IntegerField(null=True, blank=True, db_index=True)

    content = models.TextField(verbose_name=_("متن پست"))
    images = models.JSONField(
        default=list, blank=True, help_text=_("آدرس مدیاها در MinIO/S3"), null=True
    )

    def clean(self) -> None:
        if self.scope == FeedScopeChoices.BUILDING:
            if self.building_id is None:
                raise ValidationError(
                    "برای حالت اعضای ساختمان نیاز داریم به پر کردن اعضای ساختمان"
                )
            if self.neighborhood_id:
                raise ValidationError(
                    "برای حالت ساختمان نیازی به پر کردن فیلد محله نیست"
                )

        if self.scope == FeedScopeChoices.NEIGHBORHOOD:
            if self.neighborhood_id is None:
                raise ValidationError(
                    "برای حالت اعضای محله نیاز داریم به پر کردن اعضای محله"
                )
            if self.building_id:
                raise ValidationError(
                    "برای حالت محله نیازی به پر کردن فیلد ساختمان نیست"
                )

    class Meta:
        db_table = "feed_post"


class Comment(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    post = models.ForeignKey(Post, on_delete=models.DO_NOTHING, related_name="comments")
    author_user_id = models.BigIntegerField(db_index=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.DO_NOTHING,
        null=True,
        blank=True,
        related_name="replies",
    )
    content = models.TextField()

    class Meta:
        db_table = "feed_comment"


class PostReaction(ModifyMixin, SoftDeleteMixin, ActiveMixin):
    post = models.ForeignKey(
        Post, on_delete=models.DO_NOTHING, related_name="reactions"
    )
    user_id = models.BigIntegerField(db_index=True)
    reaction_type = models.CharField(
        max_length=10, choices=ReactionChoices.choices, default=ReactionChoices.LIKE
    )

    class Meta:
        db_table = "feed_reaction"


class PostReport(ModifyMixin, ActiveMixin, SoftDeleteMixin):
    post = models.ForeignKey(Post, on_delete=models.DO_NOTHING, related_name="reports")
    user_id = models.BigIntegerField(db_index=True)
    title = models.CharField(max_length=120)
    description = models.TextField()

    class Meta:
        db_table = "post_report"
