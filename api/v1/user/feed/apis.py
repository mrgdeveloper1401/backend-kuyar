from typing import List

from ninja import Router, Status
from ninja.pagination import PageNumberPagination, paginate

from api.utils.schemas import MessageOut
from api.v1.user.auth.api import _extract_user_id
from api.v1.user.feed.schemas import (
    PostOut,
    ReactionSummaryOut,
    PostCreateIn,
    PostUpdateIn,
    CommentOut,
    CommentCreateIn,
    PostReactionCreateSchema,
    PostReactionOutSchema,
)
from api.v1.user.feed.selectors import (
    get_detail_post_selector,
    list_post_building,
    list_post_neighborhood,
    list_post_comment_selector,
)
from api.v1.user.feed.services import (
    create_post,
    update_post_service,
    soft_delete_post,
    create_comment_service,
    soft_delete_comment,
    set_reaction,
)
from apps.feed_app.models import Post

router = Router(tags=["Feed"])


def _serialize_post(post: Post, reactions: dict) -> PostOut:
    return PostOut(
        id=post.id,
        author_user_id=post.author_user_id,
        scope=post.scope,
        building_id=post.building_id,
        neighborhood_id=post.neighborhood_id,
        content=post.content,
        images=post.images or [],
        created_at=post.created_at,
        updated_at=post.updated_at,
        comments_count=getattr(post, "comments_count", 0),
        reactions=ReactionSummaryOut(**reactions.get(post.id, {})),
    )


@router.post(
    "/posts/",
    response={201: PostOut, 400: MessageOut, 403: MessageOut},
    summary="ایجاد پست جدید",
)
def create_post_api(request, payload: PostCreateIn):
    """scope --> (BUILDING, NEIGHBORHOOD)"""
    user_id = _extract_user_id(request)
    post = create_post(
        user_id=user_id,
        scope=payload.scope,
        content=payload.content,
        building_id=payload.building_id,
        neighborhood_id=payload.neighborhood_id,
        images=payload.images,
    )
    return Status(201, post)


@router.get(
    "/posts/list/{building_id}",
    response={200: List[PostOut]},
    summary="لیست پست های ساختمان",
)
@paginate(PageNumberPagination, page_size=20)
def post_list_building(request, building_id: int):
    posts = list_post_building(building_id=building_id)
    return Status(200, posts)


@router.get(
    "/posts/list/neighborhood/{neighborhood_id}",
    response={200: List[PostOut]},
    summary="لیست پست های محله",
)
@paginate(PageNumberPagination, page_size=20)
def post_list_neighborhood(request, neighborhood_id: int):
    posts = list_post_neighborhood(neighborhood_id=neighborhood_id)
    return Status(200, posts)


@router.get(
    "/posts/{post_id}",
    response={200: PostOut, 403: MessageOut, 404: MessageOut},
    summary="جزئیات یک پست",
)
def get_post(request, post_id: int):
    get_obj = get_detail_post_selector(post_id=post_id)
    return Status(200, get_obj)


@router.patch(
    "/posts/{post_id}",
    response={200: PostOut, 400: MessageOut, 403: MessageOut, 404: MessageOut},
    summary="ویرایش پست",
    description="scope --> (BUILDING, NEIGHBORHOOD)",
)
def update_post(request, post_id: int, payload: PostUpdateIn):
    """ویرایش پست توسط شخصی که ان را ایجاد کرده هست"""
    user_id = _extract_user_id(request)
    post = update_post_service(
        user_id=user_id, post_id=post_id, post_data=payload.dict(exclude_unset=True)
    )
    return Status(200, post)


@router.delete(
    "/posts/{post_id}",
    response={200: MessageOut, 403: MessageOut, 404: MessageOut},
    summary="حذف پست",
)
def delete_post(request, post_id: int):
    user_id = _extract_user_id(request)
    soft_delete_post(user_id=user_id, post_id=post_id)
    return Status(200, MessageOut(success=True, message="پست حذف شد."))


@router.post(
    "/posts/{post_id}/reaction/",
    response={201: PostReactionOutSchema},
    summary="ری اکشن بر روی پست ها",
)
def create_post_reaction(request, post_id: int, data: PostReactionCreateSchema):
    user_id = _extract_user_id(request)
    reaction = set_reaction(
        user_id=user_id, post_id=post_id, reaction=data.reaction_type
    )
    return Status(201, reaction)


@router.post(
    "/posts/{post_id}/comments",
    response={201: CommentOut, 400: MessageOut, 403: MessageOut, 404: MessageOut},
    summary="ایجاد کامنت روی پست",
)
def create_comment_api(request, post_id: int, payload: CommentCreateIn):
    user_id = _extract_user_id(request)
    res = create_comment_service(
        user_id=user_id,
        post_payload=payload.dict(),
        post_id=post_id,
        parent_id=payload.parent_id,
    )
    return Status(201, res)


@router.get(
    "/posts/{post_id}/list/comments/",
    response={200: List[CommentOut], 403: MessageOut, 404: MessageOut},
    summary="لیست کامنت‌های یک پست",
)
@paginate(PageNumberPagination, page_size=20)
def list_comments(request, post_id: int):
    user_id = _extract_user_id(request)
    comments = list_post_comment_selector(post_id=post_id, user_id=user_id)
    return Status(200, comments)


@router.delete(
    "/comments/{comment_id}",
    response={200: MessageOut, 403: MessageOut, 404: MessageOut},
    summary="حذف کامنت",
)
def delete_comment(request, comment_id: int):
    user_id = _extract_user_id(request)
    soft_delete_comment(user_id=user_id, comment_id=comment_id)
    return Status(200, MessageOut(success=True, message="حذف با موفقت انجام شد"))
