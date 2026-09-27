from django.conf import settings
from django.db import models


class Category(models.TextChoices):
    CLOTHING = "clothing", "Clothing"
    ELECTRONICS = "electronics", "Electronics"
    FURNITURE = "furniture", "Furniture"
    OTHER = "other", "Other"


class Condition(models.TextChoices):
    GOOD = "good", "Good — like new or lightly used"
    FAIR = "fair", "Fair — visible wear, still usable"
    POOR = "poor", "Poor — broken or not usable"


class Item(models.Model):
    """An item a user is considering selling or recycling.

    `category` and `condition` start empty and are filled in by the
    classification service (see items.classification) once a photo has
    been analysed.
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="items"
    )
    photo = models.ImageField(upload_to="items/%Y/%m/")
    description = models.CharField(max_length=255, blank=True)

    category = models.CharField(max_length=20, choices=Category.choices, blank=True)
    condition = models.CharField(max_length=20, choices=Condition.choices, blank=True)
    classification_confidence = models.FloatField(null=True, blank=True)
    is_classified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        label = self.description or f"Item #{self.pk}"
        return f"{label} ({self.category or 'unclassified'})"
