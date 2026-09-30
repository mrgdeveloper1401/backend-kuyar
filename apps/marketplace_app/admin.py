from django.contrib import admin
from .models import (
    LocalServiceCategory,
    LocalBusiness,
    BusinessPortfolioItem,
    ServiceConversation,
    ServiceMessage,
    ServiceRequest,
    ScheduleProposal,
    ServiceReview,
    NeighborhoodNeighbor,
    BusinessReferral,
)


# ==================== دسته‌بندی خدمات ====================
@admin.register(LocalServiceCategory)
class LocalServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "slug", "parent")
    search_fields = ("title", "slug")
    list_filter = ("is_active",)
    raw_id_fields = ("parent",)
    list_per_page = 20
    show_full_result_count = False
    list_display_links = list_display


# ==================== کسب‌وکار ====================
@admin.register(LocalBusiness)
class LocalBusinessAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "owner_user_id",
        "category_id",
        "neighborhood_id",
        "status",
    )
    list_display_links = list_display
    list_per_page = 20
    raw_id_fields = ("category",)
    show_full_result_count = False
    list_filter = ("status", "created_at", "updated_at")


# ==================== نمونه‌کار کسب‌وکار ====================
@admin.register(BusinessPortfolioItem)
class BusinessPortfolioItemAdmin(admin.ModelAdmin):
    list_display = ("id", "business_id", "title", "sort_order", "is_active")
    raw_id_fields = ("business",)
    search_fields = ("title",)
    list_filter = ("is_active",)
    list_per_page = 20
    show_full_result_count = False
    list_display_links = list_display


# ==================== گفتگوی خدمات ====================
@admin.register(ServiceConversation)
class ServiceConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "business_id", "resident_user_id", "created_at")
    list_filter = ("is_active",)
    list_per_page = 20
    show_full_result_count = False
    raw_id_fields = ("business",)
    list_display_links = list_display


# ==================== پیام‌های گفتگو ====================
@admin.register(ServiceMessage)
class ServiceMessageAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "conversation_id",
        "author_user_id",
        "quoted_price",
        "created_at",
        "updated_at",
    )
    list_filter = ("is_active",)
    list_per_page = 20
    show_full_result_count = False
    list_display_links = list_display
    raw_id_fields = ("conversation",)


# ==================== درخواست خدمات ====================
@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "business_id",
        "requester_user_id",
        "status",
        "agreed_price",
        # "scheduled_start",
        "created_at",
        "updated_at",
        "is_active",
    )
    raw_id_fields = ("business",)
    list_filter = ("status", "is_active")
    list_editable = ("status",)
    list_per_page = 20
    show_full_result_count = False
    list_display_links = ("id", "business_id", "requester_user_id", "agreed_price")


# ==================== پیشنهاد زمان ====================
@admin.register(ScheduleProposal)
class ScheduleProposalAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "request_id",
        "kind",
        "proposed_by_user_id",
        "starts_at",
        "ends_at",
        "status",
    )
    list_filter = ("kind", "status")
    list_per_page = 20
    show_full_result_count = False
    list_display_links = list_display
    raw_id_fields = ("request",)


# ==================== بازخورد ====================
@admin.register(ServiceReview)
class ServiceReviewAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "request_id",
        "reviewer_user_id",
        "target",
        "rating",
        "created_at",
    )
    list_filter = ("target", "rating")
    list_per_page = 20
    show_full_result_count = False
    list_display_links = list_display
    raw_id_fields = ("request",)


# ==================== همسایگی محله ====================
@admin.register(NeighborhoodNeighbor)
class NeighborhoodNeighborAdmin(admin.ModelAdmin):
    list_display = ("id", "neighborhood_id", "neighbor_neighborhood_id")
    list_per_page = 20
    show_full_result_count = False
    list_display_links = list_display


# ==================== معرفی (رفرال) ====================
@admin.register(BusinessReferral)
class BusinessReferralAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "business_id",
        "referrer_user_id",
        "referred_user_id",
        "points_awarded",
        "created_at",
    )
    list_filter = ("is_active",)
    raw_id_fields = ("business",)
    list_per_page = 20
    show_full_result_count = False
    list_display_links = list_display
