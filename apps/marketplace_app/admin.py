from django.contrib import admin

from .models import MarketplaceItem, MarketplaceCategory


@admin.register(MarketplaceItem)
class MarketplaceItemAdmin(admin.ModelAdmin):
    pass


@admin.register(MarketplaceCategory)
class MarketplaceCategoryAdmin(admin.ModelAdmin):
    pass
