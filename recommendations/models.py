from django.db import models

from items.models import Category


class PointType(models.TextChoices):
    CLEAN_POINT = "clean_point", "Punto limpio"
    TEXTILE_CONTAINER = "textile_container", "Textile container"
    ELECTRONICS_CENTER = "electronics_center", "Electronics recycling center"
    DONATION_CENTER = "donation_center", "Donation center"


class RecyclingPoint(models.Model):
    """A physical location where an item can be recycled or donated.

    `accepted_categories` stores a comma-separated list of Category values
    (e.g. "clothing,electronics"). A plain CharField keeps the seed data
    simple to read and edit; a ManyToMany table would be the natural next
    step if this grew into a real, admin-managed dataset.
    """

    name = models.CharField(max_length=200)
    point_type = models.CharField(max_length=30, choices=PointType.choices)
    address = models.CharField(max_length=255)
    latitude = models.FloatField()
    longitude = models.FloatField()
    accepted_categories = models.CharField(
        max_length=200,
        help_text="Comma-separated category values, e.g. 'clothing,furniture'",
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def accepts(self, category: str) -> bool:
        return category in [c.strip() for c in self.accepted_categories.split(",")]

    @classmethod
    def accepting(cls, category: str):
        return [point for point in cls.objects.all() if point.accepts(category)]
