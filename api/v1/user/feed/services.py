from typing import Optional
from django.db import transaction

from api.utils.exceptions import ValidationError
from api.v1.user.building.selectors import (
    user_is_building_member,
    user_is_neighborhood_member,
)
from api.v1.user.feed.selectors import get_detail_post_selector, get_comment_selector
from apps.feed_app.models import (
    Post,
    Comment,
    PostReaction,
    FeedScopeChoices,
    ReactionChoices,
)


def can_view_post(user_id: int, post: Post) -> bool:
    """آیا کاربر اجازه دیدن پست رو داره؟"""
    if post.author_user_id == user_id:
        return True

    if post.scope == FeedScopeChoices.BUILDING:
        return user_is_building_member(user_id, post.building_id)
    if post.scope == FeedScopeChoices.NEIGHBORHOOD:
        return user_is_neighborhood_member(user_id, post.neighborhood_id)
    return False


def can_interact_with_post(user_id: int, post: Post) -> bool:
    """دیدن = تعامل (کامنت/ریکشن)."""
    return can_view_post(user_id, post)


def create_post(
    user_id: int,
    scope: FeedScopeChoices,
    content: str,
    building_id: Optional[int] = None,
    neighborhood_id: Optional[int] = None,
    images: Optional[list] = None,
) -> Post:
    # check building
    if scope == FeedScopeChoices.BUILDING:
        if not user_is_building_member(user_id, building_id):
            raise ValidationError("شما عضو تاییدشده‌ی این ساختمان نیستید.")

    # check neighborhood
    elif scope == FeedScopeChoices.NEIGHBORHOOD:
        if not user_is_neighborhood_member(user_id, neighborhood_id):
            raise ValidationError("شما ساکن این محله نیستید.")

    # return post
    return Post.objects.create(
        author_user_id=user_id,
        scope=scope,
        building_id=building_id,
        neighborhood_id=neighborhood_id,
        content=content,
        images=images or [],
    )


def update_post_service(user_id: int, post_id: int, post_data: dict) -> Post:
    # check post dose exist
    post = get_detail_post_selector(post_id=post_id)

    # check is owner post
    if post.author_user_id != user_id:
        raise ValidationError("فقط نویسنده می‌تواند پست را ویرایش کند.")

    # update post
    for key, value in post_data.items():
        if hasattr(post, key):
            setattr(post, key, value)

    post.save()
    return post


def soft_delete_post(user_id: int, post_id: int) -> None:
    post = get_detail_post_selector(post_id=post_id)

    if post.author_user_id != user_id:
        raise ValidationError("فقط نویسنده می‌تواند پست را حذف کند.")
    post.is_active = False
    post.save(update_fields=["is_active", "updated_at"])


def create_comment_service(
    user_id: int,
    post_id: int,
    post_payload: dict,
    parent_id: Optional[int] = None,
) -> Comment:
    # check post
    post = get_detail_post_selector(post_id=post_id)

    if parent_id is not None:
        try:
            Comment.objects.get(id=parent_id, post_id=post.id)
        except Comment.DoesNotExist:
            raise ValidationError("کامنت والد یافت نشد.")
    return Comment.objects.create(
        author_user_id=user_id, post_id=post_id, **post_payload
    )


def soft_delete_comment(user_id: int, comment_id) -> None:
    # get comment
    get_comment = get_comment_selector(comment_id=comment_id)

    if get_comment.author_user_id != user_id:
        raise ValidationError("فقط نویسنده می‌تواند کامنت را حذف کند.")
    get_comment.is_active = False
    get_comment.save(update_fields=["is_active", "updated_at"])


@transaction.atomic
def set_reaction(
    user_id: int,
    post: Post,
    reaction_type: ReactionChoices,
) -> PostReaction:
    if not can_interact_with_post(user_id, post):
        raise ValidationError("شما به این پست دسترسی ندارید.")

    reaction, created = PostReaction.objects.get_or_create(
        post=post,
        user_id=user_id,
        defaults={
            "reaction_type": reaction_type,
            "is_active": True,
            "is_deleted": False,
        },
    )
    if not created:
        # به‌روزرسانی reaction قبلی
        reaction.reaction_type = reaction_type
        reaction.is_deleted = False
        reaction.is_active = True
        reaction.save(update_fields=["reaction_type", "is_deleted", "is_active"])
    return reaction


@transaction.atomic
def remove_reaction(user_id: int, post: Post) -> None:
    PostReaction.objects.filter(post=post, user_id=user_id, is_deleted=False).update(
        is_deleted=True, is_active=False
    )
