from django.db import models

from ..constants import GROUPS, COMPONENTS, choices
from .user import User


class BloodTransfer(models.Model):
    """A hospital's request for existing stock held by another hospital."""

    STATUSES = ['pending', 'approved', 'dispatched', 'completed', 'rejected', 'cancelled']

    sender = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='outgoing_blood_supplies'
    )
    receiver = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='incoming_blood_supplies'
    )
    blood_group = models.CharField(max_length=3, choices=choices(GROUPS))
    component = models.CharField(max_length=30, choices=choices(COMPONENTS))
    units = models.DecimalField(max_digits=9, decimal_places=2)
    reason = models.CharField(max_length=250, blank=True)
    status = models.CharField(
        max_length=12, choices=choices(STATUSES), default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at', '-id']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(units__gt=0), name='positive_transfer_units'
            ),
            models.CheckConstraint(
                condition=~models.Q(sender=models.F('receiver')),
                name='different_transfer_hospitals',
            ),
        ]

    def __str__(self):
        return f'Transfer #{self.pk}: {self.blood_group} {self.component} ({self.status})'
