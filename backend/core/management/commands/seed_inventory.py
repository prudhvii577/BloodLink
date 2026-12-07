from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import BloodStock, User


# Fictional educational stock. Existing values are never overwritten.
DEMO_STOCK = [
    ('Meera', 'B+', 'Whole Blood', 10),
    ('Meera', 'O-', 'Packed Red Cells', 4),
    ('Meera', 'A+', 'Plasma', 6),
    ('Arjun', 'B+', 'Whole Blood', 2),
    ('Arjun', 'O+', 'Whole Blood', 8),
    ('Arjun', 'AB+', 'Platelets', 5),
    ('Kavya', 'A-', 'Packed Red Cells', 6),
    ('Kavya', 'B+', 'Plasma', 5),
    ('Nikhil', 'O+', 'Packed Red Cells', 12),
    ('Nikhil', 'AB-', 'Cryoprecipitate', 3),
    ('Diya', 'B-', 'Whole Blood', 7),
    ('Diya', 'A+', 'Platelets', 4),
]


class Command(BaseCommand):
    help = 'Add missing fictional inventory rows for the demo hospitals; existing stock is preserved.'

    @transaction.atomic
    def handle(self, *args, **options):
        created = 0
        for name, group, component, units in DEMO_STOCK:
            hospital = User.objects.filter(username=name, user_type='hospital').first()
            if hospital is None:
                continue
            _, added = BloodStock.objects.get_or_create(
                hospital=hospital, blood_group=group, component=component,
                defaults={'units_on_hand': Decimal(units)},
            )
            created += int(added)
        self.stdout.write(self.style.SUCCESS(f'Added {created} new inventory rows. Existing rows preserved.'))
