from django.db.models import Case, BooleanField
from django.db.models.expressions import When, Value

from api.utils.exceptions import ObjectNotFound
from api.v1.user.building.selectors import (
    get_building_by_id,
    user_is_neighborhood_member,
    check_neighborhood_selector,
)
from apps.feed_app.models import Post, PostReaction, Comment


def get_detail_post_selector(post_id: int) -> Post:
    try:
        obj = Post.objects.get(pk=post_id, is_active=True)
    except Post.DoesNotExist:
        raise ObjectNotFound()
    else:
        return obj


def build_reaction_summary(post_ids: list[int], user_id: int) -> dict:
    """
    خروجی: {post_id: {"like_count":..,"clap_count":..,"warn_count":..,"my_reaction":..}}
    """
    from django.db.models import Count

    qs = (
        PostReaction.objects.filter(
            post_id__in=post_ids,
            is_active=True,
        )
        .values("post_id", "reaction_type")
        .annotate(c=Count("id"))
    )

    summary: dict = {
        pid: {"like_count": 0, "clap_count": 0, "warn_count": 0, "my_reaction": None}
        for pid in post_ids
    }
    for row in qs:
        key = f"{row['reaction_type'].lower()}_count"
        if key in summary[row["post_id"]]:
            summary[row["post_id"]][key] = row["c"]

    my = PostReaction.objects.filter(
        post_id__in=post_ids,
        user_id=user_id,
        is_deleted=False,
        is_active=True,
    ).values_list("post_id", "reaction_type")
    for pid, rtype in my:
        summary[pid]["my_reaction"] = rtype

    return summary


def list_post_building(*, building_id: int) -> Post:
    return Post.objects.filter(
        is_active=True,
        building_id=building_id,
    )


def list_post_neighborhood(*, neighborhood_id: int) -> Post:
    return Post.objects.filter(
        is_active=True,
        neighborhood_id=neighborhood_id,
    )


def list_post_comment_selector(*, post_id: int, user_id: int) -> Comment:
    return (
        Comment.objects.filter(post_id=post_id, is_active=True, post__is_active=True)
        .order_by("-id")
        .annotate(
            is_owner=Case(
                When(author_user_id=user_id, then=Value(True)),
                default=Value(False),
                output_field=BooleanField(),
            )
        )
    )


def get_comment_selector(comment_id: int) -> Comment:
    try:
        return Comment.objects.get(id=comment_id, is_active=True)
    except Comment.DoesNotExist:
        raise ObjectNotFound()


def check_post_access(post_obj: Post, user_id: int) -> bool:
    """ایا کاربر به پست مورد نظر دسترسی دارد یا خیر"""
    # check_building dose exist
    if post_obj.scope == "BUILDING":
        get_obj = get_building_by_id(building_id=post_obj.building_id)
    else:
        get_obj = check_neighborhood_selector(neighborhood_id=post_obj.neighborhood_id)

    # dose post is_owner
    if post_obj.author_user_id == user_id:
        return True
    else:
        # check user in building
        user_is_neighborhood_member(
            user_id=user_id, neighborhood_id=get_obj.neighborhood_id
        )
