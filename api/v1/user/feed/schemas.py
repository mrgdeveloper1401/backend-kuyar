from typing import Optional, List
from datetime import datetime
from ninja import Schema, FilterSchema, ModelSchema
from pydantic import Field, field_validator

from apps.feed_app.models import (
    FeedScopeChoices,
    ReactionChoices,
    PostReaction,
)


class PostCreateIn(Schema):
    scope: FeedScopeChoices = FeedScopeChoices.BUILDING
    building_id: Optional[int] = Field(None, gt=0)
    neighborhood_id: Optional[int] = Field(None, gt=0)
    content: str = Field(..., min_length=1, max_length=5000)
    images: List[str] = Field(default_factory=list, max_length=10)

    @field_validator("content")
    @classmethod
    def strip_content(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("محتوای پست نمی‌تواند خالی باشد.")
        return v


class PostUpdateIn(Schema):
    content: Optional[str] = Field(None, min_length=1, max_length=5000)
    images: Optional[List[str]] = None
    building_id: Optional[int] = Field(None, gt=0)
    neighborhood_id: Optional[int] = Field(None, gt=0)
    scope: FeedScopeChoices = FeedScopeChoices.BUILDING


class CommentCreateIn(Schema):
    content: str = Field(..., min_length=1, max_length=2000)
    parent_id: Optional[int] = Field(None, gt=0)

    @field_validator("content")
    @classmethod
    def strip_content(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("محتوای کامنت نمی‌تواند خالی باشد.")
        return v


# ─────────────────────────────────────────────────────────────
#  Input — Reaction
# ─────────────────────────────────────────────────────────────


class ReactionIn(Schema):
    reaction_type: ReactionChoices = ReactionChoices.LIKE


# ─────────────────────────────────────────────────────────────
#  Filters
# ─────────────────────────────────────────────────────────────


class PostFilter(FilterSchema):
    scope: Optional[FeedScopeChoices] = None
    building_id: Optional[int] = None
    neighborhood_id: Optional[int] = None
    author_user_id: Optional[int] = None


# ─────────────────────────────────────────────────────────────
#  Output — Reaction Summary
# ─────────────────────────────────────────────────────────────


class ReactionSummaryOut(Schema):
    like_count: int = 0
    clap_count: int = 0
    warn_count: int = 0
    my_reaction: Optional[ReactionChoices] = None


# ─────────────────────────────────────────────────────────────
#  Output — Comment
# ─────────────────────────────────────────────────────────────


class CommentOut(Schema):
    id: int
    post_id: int
    author_user_id: int
    parent_id: Optional[int] = None
    content: str
    created_at: datetime
    updated_at: datetime
    is_owner: Optional[bool] = False


class CommentTreeOut(CommentOut):
    replies: List["CommentTreeOut"] = []


CommentTreeOut.model_rebuild()


# ─────────────────────────────────────────────────────────────
#  Output — Post
# ─────────────────────────────────────────────────────────────


class PostOut(Schema):
    id: int
    author_user_id: int
    scope: FeedScopeChoices
    building_id: Optional[int] = None
    neighborhood_id: Optional[int] = None
    content: str
    images: List[str] = []
    created_at: datetime
    updated_at: datetime
    is_owner: Optional[bool] = False


class PostListOut(Schema):
    items: List[PostOut]
    total: int
    page: int
    page_size: int
    has_next: bool


class PostReactionCreateSchema(Schema):
    reaction_type: ReactionChoices = ReactionChoices.LIKE


class PostReactionOutSchema(ModelSchema):
    class Meta:
        model = PostReaction
        fields = "__all__"
