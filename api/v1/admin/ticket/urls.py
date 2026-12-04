from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter

from api.v1.admin.ticket.views import SupportTicketViewSet, SupportTicketMessageViewSet

router = SimpleRouter()
app_name = "v1_admin_ticket"

router.register("support_ticket", SupportTicketViewSet, basename="support_ticket")

support_ticket_router = NestedSimpleRouter(
    router, r"support_ticket", lookup="support_ticket"
)
support_ticket_router.register(
    "ticket_message", SupportTicketMessageViewSet, basename="support_ticket_message"
)

urlpatterns = [] + router.urls + support_ticket_router.urls
