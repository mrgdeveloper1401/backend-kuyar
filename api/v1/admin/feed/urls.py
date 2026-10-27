from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter

from .views import PostViewSet, PostReactionViewSet, CommentViewSet, PostReportViewSet

app_name = "v1_feed_admin"
router = SimpleRouter()
router.register("post", PostViewSet, basename="post")

post_router = NestedSimpleRouter(router, r"post", lookup="post")
post_router.register("reaction", PostReactionViewSet, basename="reaction")
post_router.register("comments", CommentViewSet, basename="comments")
post_router.register('post_report', PostReportViewSet, basename="post_report")

urlpatterns = router.urls + post_router.urls
