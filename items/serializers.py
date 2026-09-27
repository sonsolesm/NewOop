from rest_framework import serializers

from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Item
        fields = [
            "id",
            "owner",
            "photo",
            "description",
            "category",
            "condition",
            "classification_confidence",
            "is_classified",
            "created_at",
        ]
        read_only_fields = [
            "category",
            "condition",
            "classification_confidence",
            "is_classified",
            "created_at",
        ]
