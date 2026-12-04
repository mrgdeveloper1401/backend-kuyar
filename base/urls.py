# base/urls.py
import orjson
from decouple import config
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpRequest
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from ninja import NinjaAPI, Swagger
from ninja.parser import Parser
from ninja.renderers import BaseRenderer

# from ninja.throttling import AuthRateThrottle, AnonRateThrottle
from ninja.types import DictStrAny

# router
from api.v1.user.building.api import building_router
from api.v1.user.core.api import router as core_router
from api.v1.user.notification.api import notification_router
from api.v1.user.feed.apis import router as feed_router
from api.v1.user.market_place.apis import router as market_place_router
from api.v1.user.wallet.apis import router as wallet_router
from api.v1.user.ticket.api import ticket_router

# common
from api.utils.authentication import AuthBearer
from base import settings
from base.handler import register_exception_handlers
from api.v1.user.auth.api import auth_router
from base.settings import TESTING, DEBUG


# parser
class ORJSONParser(Parser):
    def parse_body(self, request: HttpRequest) -> DictStrAny:
        return orjson.loads(request.body)


# render
class ORJSONRenderer(BaseRenderer):
    media_type = "application/json"

    def render(self, request: HttpRequest, data, *, response_status):
        return orjson.dumps(data)


# ninja api class
api = NinjaAPI(
    version="1.0",
    title="Ninja API",
    description="Ninja API",
    docs_url="/docs",
    docs=Swagger(),
    openapi_url="/openapi.json",
    parser=ORJSONParser(),
    renderer=ORJSONRenderer(),
    # throttle=[
    #     AuthRateThrottle("60/m"),
    #     AnonRateThrottle("30/m"),
    # ],
)


# initializing handler
register_exception_handlers(api)

# ninja api router
api.add_router("/auth/", auth_router)  # auth router
api.add_router("/building/", building_router, auth=AuthBearer())
api.add_router("/core/", core_router)
api.add_router("/notification/", notification_router, auth=AuthBearer())
api.add_router("/feed/", feed_router, auth=AuthBearer())
api.add_router("/market_place/", market_place_router, auth=AuthBearer())
api.add_router("/wallet/", wallet_router, auth=AuthBearer())
api.add_router("/ticket/", ticket_router, auth=AuthBearer())

# rest framework router
urlpatterns = [
    path(
        "api/v1/admin/auth/",
        include("api.v1.admin.auth.urls", namespace="v1_admin_auth"),
    ),
    path(
        "api/v1/admin/building/",
        include("api.v1.admin.building.urls", namespace="v1_admin_building"),
    ),
    path(
        "api/v1/admin/chat/",
        include("api.v1.admin.chat.urls", namespace="v1_admin_chat"),
    ),
    path(
        "api/v1/admin/core/",
        include("api.v1.admin.core.urls", namespace="v1_admin_core"),
    ),
    path(
        "api/v1/admin/feed/",
        include("api.v1.admin.feed.urls", namespace="v1_admin_feed"),
    ),
    path(
        "api/v1/admin/market_place/",
        include("api.v1.admin.market_place.urls", namespace="v1_admin_market_place"),
    ),
    path(
        "api/v1/admin/payment/",
        include("api.v1.admin.payment.urls", namespace="v1_admin_payment"),
    ),
    path(
        "api/v1/admin/ticket/",
        include("api.v1.admin.ticket.urls", namespace="v1_admin_ticket"),
    ),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/schema/swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]

# v1 project url path
urlpatterns = [path("admin/", admin.site.urls), path("api/v1/", api.urls)] + urlpatterns

# debug toolbar url
USE_DEBUG_TOOLBAR = config("USE_DEBUG_TOOLBAR", cast=bool, default=True)
if DEBUG and USE_DEBUG_TOOLBAR and not TESTING:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()

USE_MEDIA_URL = config("USE_MEDIA_URL", cast=bool, default=True)
USE_DJANGO_STORAGES = config("USE_DJANGO_STORAGES", cast=bool, default=True)
if USE_MEDIA_URL and not USE_DJANGO_STORAGES:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
