from django.contrib import admin

from .models import Item


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["id", "owner", "category", "condition", "is_classified", "created_at"]
    list_filter = ["category", "condition", "is_classified"]
    search_fields = ["description", "owner__username"]
