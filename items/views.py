from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .classification import classify_photo
from .models import Item
from .serializers import ItemSerializer


class ItemViewSet(viewsets.ModelViewSet):
    """CRUD for a user's items. Creating an item automatically classifies it."""

    serializer_class = ItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Users only ever see their own items.
        return Item.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        item = serializer.save(owner=self.request.user)
        result = classify_photo(item.photo)
        item.category = result.category
        item.condition = result.condition
        item.classification_confidence = result.confidence
        item.is_classified = True
        item.save(update_fields=["category", "condition", "classification_confidence", "is_classified"])
