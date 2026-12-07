from decimal import Decimal
from django.db import models
from ..constants import choices
from .user import User
from .blood_request import BloodRequest


class Pledge(models.Model):
    request = models.ForeignKey(BloodRequest, null=True, blank=True, on_delete=models.SET_NULL, related_name='pledges')
    donor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pledges')
    units = models.DecimalField(max_digits=7, decimal_places=2, default=Decimal('1.00'))
    status = models.CharField(max_length=12, choices=choices(['pledged', 'donated', 'withdrawn']), default='pledged')
    blood_group = models.CharField(max_length=3)
    request_title = models.CharField(max_length=200)
    hospital_name = models.CharField(max_length=150)
    donated_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['request', 'donor'], name='one_pledge_per_request_donor')]
