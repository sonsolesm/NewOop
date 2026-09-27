from rest_framework.routers import DefaultRouter

from django.urls import path

from .views import ItemRecommendationView, RecyclingPointViewSet

router = DefaultRouter()
router.register("recycling-points", RecyclingPointViewSet, basename="recycling-point")

urlpatterns = [
    path("items/<int:pk>/recommendation/", ItemRecommendationView.as_view(), name="item-recommendation"),
] + router.urls
