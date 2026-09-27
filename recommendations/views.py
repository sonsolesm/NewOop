from dataclasses import asdict

from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from items.models import Condition
from items.models import Item

from .engine import build_recommendation
from .geo import nearest_point
from .models import RecyclingPoint
from .serializers import RecommendationSerializer, RecyclingPointSerializer


class RecyclingPointViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only catalogue of recycling/donation points.

    Supports ?category=<value> to filter to points that accept that category.
    """

    serializer_class = RecyclingPointSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = RecyclingPoint.objects.all()
        category = self.request.query_params.get("category")
        if category:
            # Filter in Python (accepted_categories is a plain CSV field),
            # then re-wrap as a queryset so pagination and detail lookups
            # keep working normally.
            matching_ids = [p.id for p in queryset if p.accepts(category)]
            queryset = queryset.filter(id__in=matching_ids)
        return queryset


class ItemRecommendationView(RetrieveAPIView):
    """GET /api/items/<pk>/recommendation/?lat=&lon=

    Returns a sell/donate/recycle recommendation for one of the caller's
    own items. `lat`/`lon` are optional but required to get a specific
    nearest recycling point when the item should be recycled.
    """

    permission_classes = [IsAuthenticated]
    serializer_class = RecommendationSerializer

    def get_queryset(self):
        return Item.objects.filter(owner=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        item = self.get_object()

        if not item.is_classified:
            raise ValidationError("This item hasn't been classified yet.")

        point, distance_km = None, None
        if item.condition == Condition.POOR:
            lat = request.query_params.get("lat")
            lon = request.query_params.get("lon")
            if lat and lon:
                candidates = RecyclingPoint.accepting(item.category)
                point, distance_km = nearest_point(float(lat), float(lon), candidates)

        recommendation = build_recommendation(item.category, item.condition, point, distance_km)
        serializer = self.get_serializer(asdict(recommendation))
        return Response(serializer.data)
