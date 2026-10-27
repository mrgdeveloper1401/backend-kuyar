from drf_spectacular.utils import extend_schema
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ModelViewSet

from api.utils.paginations import CustomPagination
from api.v1.admin.feed.filters import PostFilter
from api.v1.admin.feed.serializers import (
    PostSerializer,
    PostReactionSerializer,
    PostCommentSerializer,
    PostReportSerializer,
)
from apps.feed_app.models import Post, PostReaction, Comment, PostReport


@extend_schema(tags=["v1_post"])
class PostViewSet(ModelViewSet):
    queryset = Post.objects.order_by("-id")
    pagination_class = CustomPagination
    serializer_class = PostSerializer
    filterset_class = PostFilter
    permission_classes = (IsAdminUser,)


@extend_schema(tags=["v1_post"])
class PostReactionViewSet(ModelViewSet):
    pagination_class = CustomPagination
    serializer_class = PostReactionSerializer
    permission_classes = (IsAdminUser,)

    def get_queryset(self):
        post_id = self.kwargs["post_pk"]

        get_obj = get_object_or_404(Post, id=post_id)

        return PostReaction.objects.filter(post_id=get_obj.id).order_by("id")

    def perform_create(self, serializer):
        serializer.save(user_id=self.request.user.id)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["post_id"] = self.kwargs["post_pk"]
        return context


@extend_schema(tags=["v1_post"])
class CommentViewSet(ModelViewSet):
    pagination_class = CustomPagination
    serializer_class = PostCommentSerializer
    permission_classes = (IsAdminUser,)

    def get_queryset(self):
        post_id = self.kwargs["post_pk"]
        return Comment.objects.filter(post_id=post_id).order_by("-id")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["post_id"] = self.kwargs["post_pk"]
        return context


@extend_schema(tags=["v1_post"])
class PostReportViewSet(ModelViewSet):
    pagination_class = CustomPagination
    serializer_class = PostReportSerializer
    permission_classes = (IsAdminUser,)

    def get_queryset(self):
        return PostReport.objects.filter(post_id=self.kwargs["post_pk"])

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["post_id"] = self.kwargs["post_pk"]
        return context
