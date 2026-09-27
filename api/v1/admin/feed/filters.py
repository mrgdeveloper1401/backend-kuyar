from django_filters.rest_framework import FilterSet

from apps.feed_app.models import Post


class PostFilter(FilterSet):
    class Meta:
        model = Post
        fields = ("author_user_id", "building_id", "neighborhood_id")
