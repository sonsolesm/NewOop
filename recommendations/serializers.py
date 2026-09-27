from rest_framework import serializers

from .models import RecyclingPoint


class RecyclingPointSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecyclingPoint
        fields = ["id", "name", "point_type", "address", "latitude", "longitude", "accepted_categories"]


class RecommendationSerializer(serializers.Serializer):
    action = serializers.CharField()
    message = serializers.CharField()
    platforms = serializers.ListField(child=serializers.CharField(), required=False)
    recycling_point_id = serializers.IntegerField(required=False, allow_null=True)
    recycling_point_name = serializers.CharField(required=False, allow_null=True)
    recycling_point_distance_km = serializers.FloatField(required=False, allow_null=True)
