import io

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase

from .classification import classify_photo
from .models import Category, Condition, Item

User = get_user_model()


def make_fake_photo(name="test.png", color=(255, 0, 0)):
    """Build an in-memory PNG so tests don't need real image fixtures."""
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10), color=color).save(buffer, format="PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


class ClassificationServiceTests(APITestCase):
    def test_classification_is_deterministic_for_same_photo(self):
        photo_a = make_fake_photo()
        photo_b = make_fake_photo()  # same content -> same result

        result_a = classify_photo(photo_a)
        result_b = classify_photo(photo_b)

        self.assertEqual(result_a.category, result_b.category)
        self.assertEqual(result_a.condition, result_b.condition)

    def test_classification_returns_valid_choices(self):
        result = classify_photo(make_fake_photo())

        self.assertIn(result.category, Category.values)
        self.assertIn(result.condition, Condition.values)
        self.assertTrue(0 <= result.confidence <= 1)


class ItemAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="sonsoles", password="SuperSecret123")
        self.other_user = User.objects.create_user(username="other", password="SuperSecret123")
        self.client.force_authenticate(user=self.user)

    def test_create_item_triggers_automatic_classification(self):
        url = reverse("item-list")
        photo = make_fake_photo()

        response = self.client.post(url, {"photo": photo, "description": "Old jacket"}, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        item = Item.objects.get(id=response.data["id"])
        self.assertTrue(item.is_classified)
        self.assertIn(item.category, Category.values)
        self.assertIn(item.condition, Condition.values)

    def test_user_only_sees_own_items(self):
        Item.objects.create(owner=self.other_user, photo=make_fake_photo(), category=Category.OTHER)
        mine = Item.objects.create(owner=self.user, photo=make_fake_photo(), category=Category.OTHER)

        url = reverse("item-list")
        response = self.client.get(url)

        returned_ids = [item["id"] for item in response.data["results"]]
        self.assertEqual(returned_ids, [mine.id])

    def test_unauthenticated_request_is_rejected(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(reverse("item-list"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
