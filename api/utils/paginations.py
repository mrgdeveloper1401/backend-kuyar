from rest_framework.pagination import PageNumberPagination


class CustomPagination(PageNumberPagination):
    """use drf PageNumberPagination"""

    page_size = 20
    max_page_size = 100
