from django.contrib import admin

from .models import RecyclingPoint


@admin.register(RecyclingPoint)
class RecyclingPointAdmin(admin.ModelAdmin):
    list_display = ["name", "point_type", "address", "accepted_categories"]
    list_filter = ["point_type"]
    search_fields = ["name", "address"]
