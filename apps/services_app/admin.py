from django.contrib import admin

from .models import ServiceCategory, ServiceProvider, ServiceReview


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    pass


@admin.register(ServiceProvider)
class ServiceProviderAdmin(admin.ModelAdmin):
    pass


@admin.register(ServiceReview)
class ServiceReviewAdmin(admin.ModelAdmin):
    pass
