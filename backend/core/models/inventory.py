from decimal import Decimal

from django.db import models

from ..constants import GROUPS, COMPONENTS, choices
from .user import User


class BloodStock(models.Model):
    """One stock row for each hospital, blood group and component."""

    hospital = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='blood_stock'
    )
    blood_group = models.CharField(max_length=3, choices=choices(GROUPS))
    component = models.CharField(max_length=30, choices=choices(COMPONENTS))
    units_on_hand = models.DecimalField(
        max_digits=9, decimal_places=2, default=Decimal('0.00')
    )
    units_reserved = models.DecimalField(
        max_digits=9, decimal_places=2, default=Decimal('0.00')
    )
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def units_available(self):
        return self.units_on_hand - self.units_reserved

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['hospital', 'blood_group', 'component'],
                name='unique_hospital_blood_stock',
            ),
            models.CheckConstraint(
                condition=models.Q(units_reserved__gte=0)
                & models.Q(units_on_hand__gte=models.F('units_reserved')),
                name='valid_blood_stock_quantities',
            ),
        ]

    def __str__(self):
        return f'{self.hospital.hospital_name}: {self.blood_group} {self.component}'
