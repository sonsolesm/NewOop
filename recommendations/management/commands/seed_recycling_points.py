from django.core.management.base import BaseCommand

from recommendations.models import PointType, RecyclingPoint

# Approximate, illustrative locations in Madrid for demo purposes.
# Coordinates are indicative, not verified against the official municipal
# dataset -- good enough to demo the "nearest point" feature realistically.
SEED_POINTS = [
    {
        "name": "Punto Limpio Fijo Villa de Vallecas",
        "point_type": PointType.CLEAN_POINT,
        "address": "Calle de Payaso Fofo, s/n, Madrid",
        "latitude": 40.3789,
        "longitude": -3.6142,
        "accepted_categories": "furniture,electronics,other",
    },
    {
        "name": "Punto Limpio Fijo Las Rosas",
        "point_type": PointType.CLEAN_POINT,
        "address": "Calle de Bordadores, s/n, Madrid",
        "latitude": 40.4231,
        "longitude": -3.6182,
        "accepted_categories": "furniture,electronics,other",
    },
    {
        "name": "Punto Limpio Fijo Vicálvaro",
        "point_type": PointType.CLEAN_POINT,
        "address": "Camino Viejo de Rivas, s/n, Madrid",
        "latitude": 40.3948,
        "longitude": -3.5992,
        "accepted_categories": "furniture,electronics,other",
    },
    {
        "name": "Contenedor Textil Humana - Centro",
        "point_type": PointType.TEXTILE_CONTAINER,
        "address": "Calle de Fuencarral, Madrid",
        "latitude": 40.4260,
        "longitude": -3.7020,
        "accepted_categories": "clothing",
    },
    {
        "name": "Contenedor Textil Humana - Chamberí",
        "point_type": PointType.TEXTILE_CONTAINER,
        "address": "Calle de Alonso Cano, Madrid",
        "latitude": 40.4368,
        "longitude": -3.7031,
        "accepted_categories": "clothing",
    },
    {
        "name": "Centro de Reciclaje Electrónico Norte",
        "point_type": PointType.ELECTRONICS_CENTER,
        "address": "Avenida de Asturias, Madrid",
        "latitude": 40.4680,
        "longitude": -3.6890,
        "accepted_categories": "electronics",
    },
    {
        "name": "Cáritas Ropero Solidario - Lavapiés",
        "point_type": PointType.DONATION_CENTER,
        "address": "Calle de Argumosa, Madrid",
        "latitude": 40.4083,
        "longitude": -3.7012,
        "accepted_categories": "clothing,other",
    },
]


class Command(BaseCommand):
    help = "Populate the database with a small, illustrative set of Madrid recycling/donation points."

    def handle(self, *args, **options):
        created = 0
        for data in SEED_POINTS:
            _, was_created = RecyclingPoint.objects.get_or_create(name=data["name"], defaults=data)
            created += int(was_created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete: {created} new recycling points created "
                f"({len(SEED_POINTS) - created} already existed)."
            )
        )
