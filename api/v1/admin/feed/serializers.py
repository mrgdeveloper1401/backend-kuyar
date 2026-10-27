from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import get_object_or_404
from rest_framework.serializers import ModelSerializer

from apps.feed_app.models import Post, PostReaction, Comment, PostReport


class PostSerializer(ModelSerializer):
    class Meta:
        model = Post
        exclude = ("is_deleted", "deleted_at")


class PostReactionSerializer(ModelSerializer):
    class Meta:
        model = PostReaction
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("post", "user_id")

    def create(self, validated_data):
        post_id = int(self.context.get("post_id"))
        user_id = self.context.get("request").user.id

        if not Post.objects.filter(id=post_id).exists():
            raise NotFound(detail="Post not found")

        # prevent create duplicate
        if PostReaction.objects.filter(
            is_active=True, post_id=post_id, user_id=user_id
        ).exists():
            raise ValidationError(detail="Post reaction already exists")

        return PostReaction.objects.create(post_id=post_id, **validated_data)


class PostCommentSerializer(ModelSerializer):
    class Meta:
        model = Comment
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("post", "author_user_id")

    def create(self, validated_data):
        post_id = self.context.get("post_id")
        user_id = self.context.get("request").user.id

        get_obj = get_object_or_404(Post, id=post_id)

        return Comment.objects.create(
            post_id=get_obj.id, author_user_id=user_id, **validated_data
        )


class PostReportSerializer(ModelSerializer):
    class Meta:
        model = PostReport
        exclude = ("is_deleted", "deleted_at")
        read_only_fields = ("post",)

    def create(self, validated_data):
        post_id = self.context.get("post_id")
        return PostReport.objects.create(post_id=post_id, **validated_data)
