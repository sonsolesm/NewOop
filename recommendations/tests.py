from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from items.models import Category, Condition, Item

from .engine import build_recommendation
from .geo import haversine_distance_km, nearest_point
from .models import PointType, RecyclingPoint

User = get_user_model()


class RecommendationEngineTests(APITestCase):
    def test_good_condition_recommends_selling(self):
        rec = build_recommendation(Category.CLOTHING, Condition.GOOD)
        self.assertEqual(rec.action, "sell")
        self.assertIn("Vinted", rec.platforms)

    def test_fair_condition_recommends_sell_or_donate(self):
        rec = build_recommendation(Category.ELECTRONICS, Condition.FAIR)
        self.assertEqual(rec.action, "sell_or_donate")

    def test_poor_condition_without_point_still_returns_generic_recycle_message(self):
        rec = build_recommendation(Category.FURNITURE, Condition.POOR, nearest_point=None)
        self.assertEqual(rec.action, "recycle")
        self.assertIsNone(rec.recycling_point_id)

    def test_poor_condition_with_point_includes_distance(self):
        point = RecyclingPoint(
            id=1, name="Test Point", point_type=PointType.CLEAN_POINT,
            address="x", latitude=40.4, longitude=-3.7, accepted_categories="furniture",
        )
        rec = build_recommendation(Category.FURNITURE, Condition.POOR, nearest_point=point, distance_km=1.5)
        self.assertEqual(rec.recycling_point_name, "Test Point")
        self.assertEqual(rec.recycling_point_distance_km, 1.5)


class GeoTests(APITestCase):
    def test_distance_between_identical_points_is_zero(self):
        self.assertEqual(haversine_distance_km(40.4, -3.7, 40.4, -3.7), 0)

    def test_nearest_point_picks_closest(self):
        near = RecyclingPoint(
            id=1, name="Near", point_type=PointType.CLEAN_POINT,
            address="x", latitude=40.40, longitude=-3.70, accepted_categories="other",
        )
        far = RecyclingPoint(
            id=2, name="Far", point_type=PointType.CLEAN_POINT,
            address="x", latitude=41.50, longitude=-2.50, accepted_categories="other",
        )
        point, distance = nearest_point(40.41, -3.71, [near, far])
        self.assertEqual(point.name, "Near")
        self.assertLess(distance, 10)


class RecommendationAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="sonsoles", password="SuperSecret123")
        self.client.force_authenticate(user=self.user)
        RecyclingPoint.objects.create(
            name="Punto Test", point_type=PointType.CLEAN_POINT,
            address="Madrid", latitude=40.40, longitude=-3.70, accepted_categories="furniture",
        )

    def test_recommendation_requires_classified_item(self):
        item = Item.objects.create(owner=self.user, photo="items/fake.png")
        url = reverse("item-recommendation", args=[item.id])

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_recommendation_for_poor_item_with_location_returns_nearest_point(self):
        item = Item.objects.create(
            owner=self.user, photo="items/fake.png",
            category=Category.FURNITURE, condition=Condition.POOR, is_classified=True,
        )
        url = reverse("item-recommendation", args=[item.id])

        response = self.client.get(url, {"lat": 40.41, "lon": -3.71})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["action"], "recycle")
        self.assertEqual(response.data["recycling_point_name"], "Punto Test")

    def test_cannot_get_recommendation_for_another_users_item(self):
        other_user = User.objects.create_user(username="other", password="SuperSecret123")
        item = Item.objects.create(
            owner=other_user, photo="items/fake.png",
            category=Category.OTHER, condition=Condition.GOOD, is_classified=True,
        )
        url = reverse("item-recommendation", args=[item.id])

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
