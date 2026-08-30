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
        default=list, blank=True, help_text=_("آدرس مدیاها در MinIO/S3")
    )

    # شمارنده‌ها برای کاهش JOIN و خواندن سریع فید (Denormalization)
    likes_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "feed_post"
        indexes = [
            models.Index(fields=["scope", "building_id", "-created_at"]),
            models.Index(fields=["scope", "neighborhood_id", "-created_at"]),
        ]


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
        unique_together = ("post", "user_id")
